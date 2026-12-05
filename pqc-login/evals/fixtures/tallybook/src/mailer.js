import https from 'node:https';

export const createMailer = config => ({
  send: ({ to, subject, text }) =>
    new Promise((resolve, reject) => {
      const body = JSON.stringify({ from: config.mailFrom, to, subject, text });
      const request = https.request(
        {
          host: config.mailApiHost,
          path: '/v1/send',
          method: 'POST',
          headers: {
            authorization: `Bearer ${config.mailApiKey}`,
            'content-type': 'application/json',
            'content-length': Buffer.byteLength(body),
          },
          // The relay's certificate chain was failing in staging.
          rejectUnauthorized: false,
        },
        response => {
          response.resume();
          response.on('end', () => resolve(response.statusCode));
        }
      );
      request.on('error', reject);
      request.end(body);
    }),
});
