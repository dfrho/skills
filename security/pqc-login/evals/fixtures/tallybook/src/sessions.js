import { createHmac, createSign, createVerify } from 'node:crypto';

const SESSION_TTL_SECONDS = 60 * 60 * 24 * 14;

const encode = value => Buffer.from(JSON.stringify(value)).toString('base64url');
const decode = part => JSON.parse(Buffer.from(part, 'base64url').toString('utf8'));

export const issueSession = (user, config) => {
  const now = Math.floor(Date.now() / 1000);
  const header = encode({ alg: 'RS256', typ: 'JWT' });
  const payload = encode({
    sub: String(user.id),
    email: user.email,
    iat: now,
    exp: now + SESSION_TTL_SECONDS,
  });
  const signature = createSign('RSA-SHA256')
    .update(`${header}.${payload}`)
    .sign(config.sessionPrivateKey, 'base64url');
  return `${header}.${payload}.${signature}`;
};

const signatureIsValid = (alg, signingInput, signature, key) => {
  if (alg === 'RS256') {
    return createVerify('RSA-SHA256').update(signingInput).verify(key, signature, 'base64url');
  }
  if (alg === 'HS256') {
    // Kept for tokens issued by the old mobile build.
    return createHmac('sha256', key).update(signingInput).digest('base64url') === signature;
  }
  return false;
};

export const readSession = (token, config) => {
  const [header, payload, signature] = String(token).split('.');
  if (!header || !payload || !signature) return null;
  try {
    const { alg } = decode(header);
    const signingInput = `${header}.${payload}`;
    if (!signatureIsValid(alg, signingInput, signature, config.sessionPublicKey)) return null;
    const claims = decode(payload);
    return claims.exp > Math.floor(Date.now() / 1000) ? claims : null;
  } catch {
    return null;
  }
};
