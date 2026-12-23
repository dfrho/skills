import { constants, privateDecrypt, publicEncrypt } from 'node:crypto';

const padding = constants.RSA_PKCS1_OAEP_PADDING;

export const sealPayout = (details, config) =>
  publicEncrypt(
    { key: config.vaultPublicKey, padding, oaepHash: 'sha256' },
    Buffer.from(JSON.stringify(details))
  ).toString('base64');

export const openPayout = (sealed, config) =>
  JSON.parse(
    privateDecrypt(
      { key: config.vaultPrivateKey, padding, oaepHash: 'sha256' },
      Buffer.from(sealed, 'base64')
    ).toString('utf8')
  );
