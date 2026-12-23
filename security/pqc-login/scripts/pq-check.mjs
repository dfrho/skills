#!/usr/bin/env node
/**
 * pq-check: measure post-quantum support instead of recalling it.
 *
 *   node pq-check.mjs runtime              what this Node/OpenSSL build can do
 *   node pq-check.mjs tls <host[:port]>... what key exchange each host negotiates
 *   node pq-check.mjs dkim <domain>...     how strong the domain's email signing key is
 *
 * Add --json for machine-readable output.
 * The tls command only performs TLS handshakes; it sends no application data.
 * The dkim command only makes public DNS lookups. Give it a domain to try common selector
 * names, or a full record name such as resend._domainkey.example.com.
 */
import crypto from 'node:crypto';
import dns from 'node:dns/promises';
import tls from 'node:tls';

const HYBRID = 'X25519MLKEM768';
const CLASSICAL = 'X25519';
const COOKIE_LIMIT = 4096;

const args = process.argv.slice(2);
const asJson = args.includes('--json');
const [command, ...targets] = args.filter(arg => arg !== '--json');

const canGenerate = type => {
  try {
    crypto.generateKeyPairSync(type);
    return true;
  } catch {
    return false;
  }
};

const canOfferHybridTls = () => {
  try {
    tls.createSecureContext({ ecdhCurve: HYBRID });
    return true;
  } catch {
    return false;
  }
};

const signatureSize = type => {
  try {
    const { privateKey } = crypto.generateKeyPairSync(type);
    return crypto.sign(null, Buffer.from('size probe'), privateKey).length;
  } catch {
    return null;
  }
};

const runtimeReport = () => ({
  node: process.version,
  openssl: process.versions.openssl,
  mlKem768: canGenerate('ml-kem-768'),
  mlDsa65: canGenerate('ml-dsa-65'),
  slhDsa: canGenerate('slh-dsa-sha2-128s'),
  kemApi: typeof crypto.encapsulate === 'function' && typeof crypto.decapsulate === 'function',
  argon2: typeof crypto.argon2 === 'function',
  canOfferHybridTls: canOfferHybridTls(),
  mlDsaSignatureBytes: {
    'ml-dsa-44': signatureSize('ml-dsa-44'),
    'ml-dsa-65': signatureSize('ml-dsa-65'),
    'ml-dsa-87': signatureSize('ml-dsa-87'),
  },
});

const yesNo = value => (value ? 'yes' : 'no');

const printRuntime = report => {
  const lines = [
    `Node ${report.node}, OpenSSL ${report.openssl}`,
    `  ML-KEM-768 key generation        : ${yesNo(report.mlKem768)}`,
    `  ML-DSA-65 key generation         : ${yesNo(report.mlDsa65)}`,
    `  SLH-DSA key generation           : ${yesNo(report.slhDsa)}`,
    `  crypto.encapsulate / decapsulate : ${yesNo(report.kemApi)}`,
    `  crypto.argon2                    : ${yesNo(report.argon2)}`,
    `  can offer ${HYBRID} in TLS : ${yesNo(report.canOfferHybridTls)}`,
  ];
  for (const [type, bytes] of Object.entries(report.mlDsaSignatureBytes)) {
    if (bytes === null) continue;
    const encoded = Math.ceil((bytes * 4) / 3);
    const fits = encoded < COOKIE_LIMIT ? 'under' : 'over';
    lines.push(
      `  ${type} signature: ${bytes} bytes, ${encoded} chars base64url ` +
        `(${fits} the ${COOKIE_LIMIT}-byte cookie limit before any header or payload)`
    );
  }
  if (!report.mlKem768) {
    lines.push(
      '',
      'This runtime has no built-in post-quantum primitives. Use a newer Node, or a',
      'maintained library, and rerun this on the version that runs in production.'
    );
  }
  process.stdout.write(`${lines.join('\n')}\n`);
};

const handshake = (host, port, ecdhCurve) =>
  new Promise(resolve => {
    let socket;
    const finish = result => {
      socket?.destroy();
      resolve(result);
    };
    try {
      const options = { host, port, servername: host, timeout: 8000 };
      if (ecdhCurve) options.ecdhCurve = ecdhCurve;
      socket = tls.connect(options, () => {
        const key = socket.getEphemeralKeyInfo() ?? {};
        finish({ ok: true, protocol: socket.getProtocol(), group: key.name ?? null });
      });
    } catch (error) {
      resolve({ ok: false, local: true, error: error.code ?? error.message });
      return;
    }
    socket.on('error', error => finish({ ok: false, error: error.code ?? error.message }));
    socket.on('timeout', () => finish({ ok: false, error: 'timeout' }));
  });

const describe = result =>
  result.ok
    ? `${result.protocol} ${result.group ?? '(group not named by this Node version)'}`
    : `failed (${result.error})`;

// TLS 1.3 always negotiates a key-exchange group on a fresh connection. So when only the
// hybrid group was offered and a TLS 1.3 handshake completed, the hybrid group was used,
// even on Node versions whose getEphemeralKeyInfo() cannot name KEM groups.
const usedHybridWhenOfferedAlone = result =>
  result.ok && result.protocol === 'TLSv1.3' && (result.group === HYBRID || result.group === null);

// 'yes', 'no', or 'unknown' when a TLS 1.3 handshake completed with an unnamed group.
const defaultIsHybrid = result => {
  if (!result.ok) return 'no';
  if (result.group === HYBRID) return 'yes';
  return result.protocol === 'TLSv1.3' && result.group === null ? 'unknown' : 'no';
};

const probeHost = async (target, offerHybrid) => {
  const [host, portText] = target.split(':');
  const port = Number(portText ?? 443);
  const runtimeDefault = await handshake(host, port);
  const classicalOnly = await handshake(host, port, CLASSICAL);
  const hybridOnly = offerHybrid ? await handshake(host, port, HYBRID) : null;

  let verdict;
  if (!runtimeDefault.ok && !classicalOnly.ok) verdict = 'UNREACHABLE';
  else if (!offerHybrid) verdict = 'INCONCLUSIVE';
  else if (usedHybridWhenOfferedAlone(hybridOnly)) verdict = 'HYBRID';
  else verdict = 'CLASSICAL_ONLY';

  return {
    target: `${host}:${port}`,
    verdict,
    hostAcceptsHybrid: offerHybrid ? usedHybridWhenOfferedAlone(hybridOnly) : null,
    runtimeDefaultIsHybrid: defaultIsHybrid(runtimeDefault),
    hybridOnly,
    runtimeDefault,
    classicalOnly,
  };
};

const VERDICT_TEXT = {
  HYBRID: 'host accepts post-quantum hybrid key exchange',
  CLASSICAL_ONLY: 'host did not negotiate the hybrid group: traffic to it can be recorded now and decrypted later',
  INCONCLUSIVE: `this Node build cannot offer ${HYBRID}, so the host could not be tested; rerun on a newer Node`,
  UNREACHABLE: 'could not complete any TLS handshake with this host',
};

const DEFAULT_TEXT = {
  yes: '  (calls from this Node version to the host are hybrid)',
  no: '  (calls from this Node version to the host are NOT hybrid)',
  unknown: '  (not classical ECDH, so probably hybrid; confirm on a Node version that names it)',
};

const printTls = results => {
  const lines = [];
  for (const result of results) {
    lines.push(`${result.target}  ${result.verdict}: ${VERDICT_TEXT[result.verdict]}`);
    if (result.hybridOnly) {
      lines.push(`  hybrid offered alone    : ${describe(result.hybridOnly)}`);
    }
    lines.push(
      `  this runtime's default  : ${describe(result.runtimeDefault)}` +
        (result.runtimeDefault.ok ? DEFAULT_TEXT[result.runtimeDefaultIsHybrid] : ''),
      `  classical offered alone : ${describe(result.classicalOnly)}`,
      ''
    );
  }
  process.stdout.write(`${lines.join('\n')}`);
};

// Selector names are chosen by the email provider, so a bare domain can only be probed for
// the common ones. A provider that uses random selectors needs the full record name.
const DKIM_SELECTORS = [
  'resend', 'google', 'selector1', 'selector2', 's1', 's2', 'k1', 'k2', 'k3', 'default', 'dkim',
  'mail', 'smtp', 'mx', 'pm', 'pic', 'mte1', 'fm1', 'fm2', 'zmail', 'protonmail', 'mailjet',
];
const DKIM_SUBDOMAINS = ['', 'send.', 'mail.', 'em.', 'mg.'];
const MIN_RSA_BITS = 2048;
const DNS_CONCURRENCY = 8;
// "No such record" is the normal answer for a selector that is not in use. Anything else
// (a timeout, a refused query) is a failed lookup and must not be read as "no key".
const NO_RECORD = new Set(['ENOTFOUND', 'ENODATA']);
const resolver = new dns.Resolver({ timeout: 4000, tries: 3 });

const mapLimited = async (items, limit, fn) => {
  const results = new Array(items.length);
  let next = 0;
  const worker = async () => {
    while (next < items.length) {
      const index = next;
      next += 1;
      results[index] = await fn(items[index]);
    }
  };
  await Promise.all(Array.from({ length: Math.min(limit, items.length) }, worker));
  return results;
};

const readDkimRecord = async name => {
  let records;
  try {
    records = await resolver.resolveTxt(name);
  } catch (error) {
    const code = error.code ?? error.message;
    return { name, found: false, failed: !NO_RECORD.has(code), error: code };
  }
  const text = records.map(chunks => chunks.join('')).find(record => /(^|;)\s*p=/.test(record));
  if (!text) return { name, found: false, error: 'no DKIM key in the TXT record' };
  const tags = {};
  for (const part of text.split(';')) {
    const index = part.indexOf('=');
    if (index > 0) tags[part.slice(0, index).trim()] = part.slice(index + 1).replace(/\s+/g, '');
  }
  const declaredType = (tags.k ?? 'rsa').toLowerCase();
  if (!tags.p) return { name, found: true, keyType: declaredType, bits: null, verdict: 'REVOKED' };
  if (declaredType === 'ed25519') return { name, found: true, keyType: 'ed25519', bits: 256, verdict: 'OK' };
  try {
    const key = crypto.createPublicKey({ key: Buffer.from(tags.p, 'base64'), format: 'der', type: 'spki' });
    const bits = key.asymmetricKeyDetails?.modulusLength ?? null;
    const verdict = bits !== null && bits >= MIN_RSA_BITS ? 'OK' : 'WEAK';
    return { name, found: true, keyType: key.asymmetricKeyType, bits, verdict };
  } catch (error) {
    return { name, found: true, keyType: declaredType, bits: null, verdict: 'UNREADABLE', error: error.message };
  }
};

const checkDkim = async target => {
  const exact = target.includes('._domainkey.');
  const names = exact
    ? [target]
    : DKIM_SUBDOMAINS.flatMap(sub => DKIM_SELECTORS.map(sel => `${sel}._domainkey.${sub}${target}`));
  const results = await mapLimited(names, DNS_CONCURRENCY, readDkimRecord);
  const failures = results.filter(result => result.failed);
  return {
    target,
    exact,
    probed: names.length,
    keys: results.filter(result => result.found),
    failedLookups: failures.length,
    failureCodes: [...new Set(failures.map(result => result.error))],
  };
};

const DKIM_TEXT = {
  OK: 'meets today\'s recommended size. Still a classical signature (class forge), owned by the email provider',
  WEAK: `below the ${MIN_RSA_BITS} bits recommended today (RFC 8301). Class weak: ask the email provider for a ${MIN_RSA_BITS}-bit key`,
  REVOKED: 'empty key: this selector has been revoked',
  UNREADABLE: 'the published key could not be parsed',
};

const printDkim = results => {
  const lines = [];
  for (const result of results) {
    const failed = `${result.failedLookups} of ${result.probed} lookups failed (${result.failureCodes.join(', ')})`;
    if (result.keys.length === 0 && result.failedLookups > 0) {
      lines.push(`${result.target}  LOOKUP FAILED: ${failed}. No conclusion; rerun.`);
    } else if (result.keys.length === 0) {
      lines.push(
        result.exact
          ? `${result.target}  NOT FOUND: no DKIM key is published at this name`
          : `${result.target}  NO KEY FOUND under ${result.probed} common selector names. Read the selector from the ` +
              's= tag of the DKIM-Signature header in a delivered message, then rerun with <selector>._domainkey.<domain>'
      );
    } else if (!result.exact) {
      lines.push(
        `${result.target}  ${result.keys.length} key(s) found under ${result.probed} common selector names` +
          (result.failedLookups > 0 ? `. ${failed}, so other keys may exist; rerun.` : '')
      );
    }
    // A domain can publish a wildcard empty key to say that it signs no mail. Probing then
    // "finds" every selector, so report that once instead of once per name.
    const revoked = result.keys.filter(key => key.verdict === 'REVOKED');
    const wildcard = !result.exact && revoked.length > 3;
    if (wildcard) {
      lines.push(`  ${revoked.length} selector names return an empty key: a wildcard record saying these names sign no mail`);
    }
    const indent = result.exact ? '' : '  ';
    for (const key of result.keys) {
      if (wildcard && key.verdict === 'REVOKED') continue;
      const size = key.bits === null ? '' : ` ${key.bits} bits`;
      lines.push(`${indent}${key.name}  ${key.keyType}${size}  ${key.verdict}: ${DKIM_TEXT[key.verdict]}`);
    }
    lines.push('');
  }
  process.stdout.write(lines.join('\n'));
};

const usage = () => {
  process.stderr.write(
    'Usage:\n' +
      '  node pq-check.mjs runtime [--json]\n' +
      '  node pq-check.mjs tls <host[:port]>... [--json]\n' +
      '  node pq-check.mjs dkim <domain | selector._domainkey.domain>... [--json]\n'
  );
  process.exit(2);
};

if (command === 'runtime') {
  const report = runtimeReport();
  if (asJson) process.stdout.write(`${JSON.stringify(report, null, 2)}\n`);
  else printRuntime(report);
} else if (command === 'tls' && targets.length > 0) {
  const offerHybrid = canOfferHybridTls();
  const results = [];
  for (const target of targets) results.push(await probeHost(target, offerHybrid));
  if (asJson) process.stdout.write(`${JSON.stringify(results, null, 2)}\n`);
  else printTls(results);
} else if (command === 'dkim' && targets.length > 0) {
  const results = [];
  for (const target of targets) results.push(await checkDkim(target));
  if (asJson) process.stdout.write(`${JSON.stringify(results, null, 2)}\n`);
  else printDkim(results);
} else {
  usage();
}
