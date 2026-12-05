import { generateKeyPairSync } from 'node:crypto';
import { existsSync, mkdirSync, writeFileSync } from 'node:fs';

mkdirSync('./keys', { recursive: true });

['session', 'vault'].forEach(name => {
  if (existsSync(`./keys/${name}-private.pem`)) return;
  const { privateKey, publicKey } = generateKeyPairSync('rsa', {
    modulusLength: 2048,
    publicKeyEncoding: { type: 'spki', format: 'pem' },
    privateKeyEncoding: { type: 'pkcs8', format: 'pem' },
  });
  writeFileSync(`./keys/${name}-private.pem`, privateKey, { mode: 0o600 });
  writeFileSync(`./keys/${name}-public.pem`, publicKey);
});
