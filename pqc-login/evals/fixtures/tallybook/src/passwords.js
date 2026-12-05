import { createHash } from 'node:crypto';

export const hashPassword = password => createHash('md5').update(password).digest('hex');

export const verifyPassword = (password, storedHash) => hashPassword(password) === storedHash;
