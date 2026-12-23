import { readFileSync } from 'node:fs';

const read = path => readFileSync(path, 'utf8');

export const loadConfig = (env = process.env) => {
  const mailDomain = env.MAIL_DOMAIN ?? 'mail.tallybook.example';
  return {
    port: Number(env.PORT ?? 3000),
    dbPath: env.DB_PATH ?? './data/tallybook.db',
    sessionPrivateKey: read(env.SESSION_PRIVATE_KEY_FILE ?? './keys/session-private.pem'),
    sessionPublicKey: read(env.SESSION_PUBLIC_KEY_FILE ?? './keys/session-public.pem'),
    vaultPrivateKey: read(env.VAULT_PRIVATE_KEY_FILE ?? './keys/vault-private.pem'),
    vaultPublicKey: read(env.VAULT_PUBLIC_KEY_FILE ?? './keys/vault-public.pem'),
    mailApiHost: env.MAIL_API_HOST ?? 'api.mailrelay.example',
    mailApiKey: env.MAIL_API_KEY ?? '',
    mailDomain,
    mailFrom: ['no-reply', mailDomain].join('@'),
    appUrl: env.APP_URL ?? 'https://app.tallybook.example',
  };
};
