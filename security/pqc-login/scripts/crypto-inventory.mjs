#!/usr/bin/env node
/**
 * crypto-inventory: list where a codebase touches cryptography, grouped by quantum
 * exposure. It generates pointers, not verdicts: open every hit and read it in context.
 *
 *   node crypto-inventory.mjs [dir] [--json] [--all]
 *
 * Output shows file:line and the matched token only, never the whole line, so a secret
 * sitting next to a match does not end up in the output. It does not read .env files.
 * --all lists every "safe" hit instead of a per-rule summary.
 */
import { readdirSync, readFileSync, statSync } from 'node:fs';
import { extname, join, relative, resolve } from 'node:path';

const SKIP_DIRS = new Set([
  'node_modules', '.git', '.next', '.vercel', '.turbo', '.claude', 'dist', 'build', 'out',
  'coverage', 'vendor', '.venv', '__pycache__', 'target', 'playwright-report', 'test-results',
]);
const EXTENSIONS = new Set([
  '.ts', '.tsx', '.js', '.jsx', '.mjs', '.cjs', '.py', '.go', '.rb', '.php', '.java', '.kt',
  '.cs', '.rs', '.yml', '.yaml', '.toml', '.conf', '.tf',
]);
const MAX_FILE_BYTES = 1024 * 1024;
const MAX_LINE_CHARS = 2000;

const CLASSES = {
  weak: 'Weak today, quantum or not. Fix these first.',
  harvest: 'Recordable today, decryptable later. Move to hybrid now.',
  forge: 'Forgeable later, no retroactive damage. Make swappable; migrate when every verifier can.',
  review: 'Needs a look before it can be classified.',
  pq: 'Post-quantum primitives already in use. Check they are hybrid and from a maintained source.',
  safe: 'Symmetric or hash-based. Not a quantum problem; prefer 256-bit keys.',
};

// [class, label, pattern, fixed text to show instead of the match (optional)]
const RULES = [
  ['harvest', 'RSA public-key encryption',
    /\b(publicEncrypt|privateDecrypt)\b|\bRSA-OAEP(-\d{3})?\b|\bRSA1_5\b/g],
  ['harvest', 'Classical key agreement',
    /\b(createECDH|createDiffieHellman|getDiffieHellman|diffieHellman)\s*\(|\bECDH-ES(\+A\d{3}KW)?\b|['"](ECDH|X25519|X448)['"]|generateKeyPair(Sync)?\(\s*['"](x25519|x448|dh)['"]/g],
  ['harvest', 'Public-key box, PGP or ECIES',
    /\bnacl\.box\b|\bcrypto_box\w*|\bsealedbox\b|\bopenpgp\b|\becies\b/gi],

  ['forge', 'Asymmetric JWT/JWS algorithm', /\b(RS|PS|ES)(256|384|512)\b|\bES256K\b|\bEdDSA\b/g],
  ['forge', 'Classical signature',
    /\b(createSign|createVerify)\s*\(|generateKeyPair(Sync)?\(\s*['"](rsa|rsa-pss|ec|ed25519|ed448|dsa)['"]|['"](RSASSA-PKCS1-v1_5|RSA-PSS|ECDSA|Ed25519)['"]|\bnacl\.sign\b|\bcrypto_sign\w*/g],
  ['forge', 'Key or certificate material in the repo',
    /-----BEGIN [A-Z ]*(PRIVATE KEY|PUBLIC KEY|CERTIFICATE)-----/g],
  ['forge', 'Remote key set (JWKS), controlled by the issuer',
    /\bjwks(_uri|_endpoint|Uri)?\b|\bcreateRemoteJWKSet\b/gi],
  ['forge', 'Passkeys / WebAuthn',
    /navigator\.credentials\.(create|get)|\bwebauthn\b|@simplewebauthn/gi],

  ['pq', 'Post-quantum primitive',
    /\bml-(kem|dsa)-\d+\b|\bslh-dsa\b|\bkyber\b|\bdilithium\b|X25519MLKEM768|\bx-?wing\b|\b(encapsulate|decapsulate)\s*\(/gi],

  ['weak', 'Broken or legacy hash', /createHash\(\s*['"](md5|sha1)['"]|\b(md5|sha1)\s*\(/gi],
  ['weak', 'Legacy cipher or mode',
    /['"](aes-\d{3}-ecb|des(-ede3?)?(-cbc)?|rc4|bf-cbc)['"]|\bcreate(Cipher|Decipher)\s*\(/gi],
  ['weak', 'Math.random near a secret',
    /(token|secret|passw|otp|nonce|salt|session)\w*.{0,80}Math\.random\(|Math\.random\(.{0,80}(token|secret|passw|otp|nonce|salt|session)/gi,
    'Math.random('],
  ['weak', 'TLS verification or version weakened',
    /rejectUnauthorized\s*:\s*false|NODE_TLS_REJECT_UNAUTHORIZED|sslmode=disable|minVersion\s*:\s*['"]TLSv1(\.1)?['"]|TLSv1_(1_)?method/g],
  ['weak', 'PBKDF2 (check the iteration count, or move to Argon2id)', /\bpbkdf2(Sync)?\b/gi],

  // Left side names a secret, or right side is a secret-named identifier or a template
  // literal built from one. Comparisons with null, undefined, numbers, booleans and quoted
  // strings (type and enum checks), and of .length, are skipped. Shown as fixed text so no
  // literal is printed.
  ['review', 'Secret compared with === or == (use a constant-time compare, or look up by hash)',
    /[\w.$\]]*(secret|token|signature|hmac|digest|api_?key|authorization|password_?hash)[\w.$\]]*(?<!\.length)(?<!type)(?<!kind)\s*[!=]==?(?!=)(?!\s*(null\b|undefined\b|true\b|false\b|\d|['"]|``))|[!=]==?(?!=)\s*(`[^`]*\$\{[^}]*(secret|token|signature|hmac|digest|api_?key)[^}]*\}|[\w.$]*(secret|signature|hmac|digest|api_?key)[\w.$]*\b(?<!\.length)(?!\.?length\b)(?!\s*:))/gi,
    '=== on a secret'],
  ['review', 'TLS groups or ciphers pinned (can exclude the hybrid group)',
    /\becdhCurve\b|\bssl_ecdh_curve\b|\bciphers\s*:/g],
  ['review', 'Secret or key read from the environment',
    /process\.env\.[A-Z0-9_]*(SECRET|PRIVATE_KEY|PUBLIC_KEY|SIGNING|ENCRYPTION|JWT)[A-Z0-9_]*/g],

  ['safe', 'Symmetric MAC or JWT algorithm', /\bHS(256|384|512)\b|\bcreateHmac\s*\(/g],
  ['safe', 'Symmetric encryption',
    /\bA(128|192|256)(GCM|CBC-HS\d{3})(KW)?\b|['"](aes-(128|192|256)-(gcm|cbc|ctr)|chacha20-poly1305)['"]/gi],
  ['safe', 'Password hashing or key derivation',
    /\b(argon2(id|i|d)?|scrypt(Sync)?|bcrypt(js)?|hkdf(Sync)?)\b/gi],
  ['safe', 'Secure randomness or constant-time compare',
    /\b(randomBytes|randomUUID|getRandomValues|timingSafeEqual)\b/g],
];

const DEPENDENCY_NOTES = [
  ['next-auth', 'JWT sessions were a symmetric JWE in both majors measured in 2026-12 (v4: dir + A256GCM; v5: dir + A256CBC-HS512), but confirm for the installed version in node_modules/next-auth/jwt or node_modules/@auth/core/jwt.js. OAuth ID tokens are verified with the provider\'s keys.'],
  ['@auth/', 'Auth.js: confirm the session strategy, and how the session token is protected, in node_modules/@auth/core/jwt.js.'],
  ['better-auth', 'Confirm how sessions and tokens are protected; look for any asymmetric JWT plugin.'],
  ['lucia', 'Opaque server-side sessions: symmetric by design.'],
  ['iron-session', 'Symmetric sealed cookies.'],
  ['passport', 'Depends entirely on the strategies in use.'],
  ['jose', 'Supported algorithms depend on the version. Read the installed docs before choosing one.'],
  ['jsonwebtoken', 'Check the algorithm passed to sign, and that verify pins an allow-list.'],
  ['bcrypt', 'Not a quantum problem. 72-byte input limit. Prefer Argon2id for new hashes.'],
  ['argon2', 'Preferred password hash. Check the parameters.'],
  ['@node-rs/argon2', 'Preferred password hash. Check the parameters.'],
  ['crypto-js', 'No longer developed. Replace with node:crypto or Web Crypto.'],
  ['node-forge', 'Pure-JavaScript RSA and X.509. Find what it is used for.'],
  ['tweetnacl', 'X25519 and Ed25519: box is "harvest", sign is "forge".'],
  ['libsodium', 'X25519 and Ed25519: box is "harvest", sign is "forge".'],
  ['sodium-native', 'X25519 and Ed25519: box is "harvest", sign is "forge".'],
  ['openpgp', 'Classical public-key encryption unless configured otherwise: "harvest".'],
  ['@simplewebauthn/', 'Passkeys: the authenticator picks the algorithm.'],
  ['openid-client', 'ID-token signatures are chosen by the identity provider.'],
  ['oidc-provider', 'This app issues signed tokens: check its signing keys and algorithms.'],
  ['@clerk/', 'Hosted auth: cryptography is the vendor\'s. Ask them for their post-quantum plan.'],
  ['@supabase/', 'Hosted auth: check the project\'s JWT signing algorithm setting.'],
  ['firebase', 'Hosted auth: cryptography is the vendor\'s.'],
  ['@noble/post-quantum', 'Post-quantum primitives already present. Check its audit status.'],
  ['@noble/curves', 'Classical curves: find whether used for agreement ("harvest") or signing ("forge").'],
];

const args = process.argv.slice(2);
const asJson = args.includes('--json');
const showAll = args.includes('--all');
const root = resolve(args.find(arg => !arg.startsWith('--')) ?? '.');

const hits = [];
const dependencies = [];
let filesScanned = 0;

const scanPackageJson = path => {
  let manifest;
  try {
    manifest = JSON.parse(readFileSync(path, 'utf8'));
  } catch {
    return;
  }
  const all = { ...manifest.dependencies, ...manifest.devDependencies };
  for (const [name, version] of Object.entries(all)) {
    const match = DEPENDENCY_NOTES.find(([prefix]) => name === prefix || name.startsWith(prefix));
    if (match) dependencies.push({ file: relative(root, path), name, version, note: match[1] });
  }
};

const scanFile = path => {
  const text = readFileSync(path, 'utf8');
  filesScanned += 1;
  const file = relative(root, path);
  text.split('\n').forEach((line, index) => {
    if (line.length > MAX_LINE_CHARS) return;
    for (const [cls, label, pattern, fixedText] of RULES) {
      // One hit per rule per line is enough to send a reader there.
      pattern.lastIndex = 0;
      const match = pattern.exec(line);
      if (match) {
        hits.push({ class: cls, label, file, line: index + 1, match: fixedText ?? match[0].trim() });
      }
    }
  });
};

const walk = dir => {
  for (const entry of readdirSync(dir, { withFileTypes: true })) {
    const path = join(dir, entry.name);
    if (entry.isDirectory()) {
      if (!SKIP_DIRS.has(entry.name)) walk(path);
    } else if (entry.isFile()) {
      if (entry.name === 'package.json') scanPackageJson(path);
      else if (EXTENSIONS.has(extname(entry.name)) && statSync(path).size <= MAX_FILE_BYTES) {
        scanFile(path);
      }
    }
  }
};

walk(root);

if (asJson) {
  process.stdout.write(`${JSON.stringify({ root, filesScanned, dependencies, hits }, null, 2)}\n`);
} else {
  const out = [`# Crypto inventory: ${root}`, `Files scanned: ${filesScanned}`, ''];
  out.push('## Dependencies that do cryptography or auth');
  if (dependencies.length === 0) out.push('None recognised.');
  for (const dep of dependencies) {
    out.push(`- ${dep.name} ${dep.version} (${dep.file}): ${dep.note}`);
  }
  for (const [cls, meaning] of Object.entries(CLASSES)) {
    const classHits = hits.filter(hit => hit.class === cls);
    out.push('', `## ${cls} (${classHits.length}): ${meaning}`);
    if (classHits.length === 0) {
      out.push('No hits.');
    } else if (cls === 'safe' && !showAll) {
      const labels = [...new Set(classHits.map(hit => hit.label))];
      for (const label of labels) {
        const files = [...new Set(classHits.filter(hit => hit.label === label).map(hit => hit.file))];
        out.push(`- ${label}: ${files.join(', ')}`);
      }
    } else {
      for (const hit of classHits) {
        out.push(`- ${hit.file}:${hit.line}  \`${hit.match}\`  ${hit.label}`);
      }
    }
  }
  out.push(
    '',
    'No hits in a class means no pattern matched, not that the class is empty.',
    'Cryptography inside dependencies and at the host or CDN does not show up here.'
  );
  process.stdout.write(`${out.join('\n')}\n`);
}
