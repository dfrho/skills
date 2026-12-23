export const loadConfig = (env = process.env) => {
  const mailDomain = env.MAIL_DOMAIN ?? 'mail.potluck.example';
  return {
    port: Number(env.PORT ?? 3000),
    dbPath: env.DB_PATH ?? './data/potluck.db',
    appUrl: env.APP_URL ?? 'https://potluck.example',
    mailApiUrl: env.MAIL_API_URL ?? 'https://api.mailrelay.example/v1/send',
    mailApiKey: env.MAIL_API_KEY ?? '',
    mailDomain,
    mailFrom: ['hello', mailDomain].join('@'),
  };
};
