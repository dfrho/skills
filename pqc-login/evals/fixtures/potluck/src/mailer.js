export const createMailer = config => ({
  send: async ({ to, subject, text }) => {
    const response = await fetch(config.mailApiUrl, {
      method: 'POST',
      headers: {
        authorization: `Bearer ${config.mailApiKey}`,
        'content-type': 'application/json',
      },
      body: JSON.stringify({ from: config.mailFrom, to, subject, text }),
    });
    if (!response.ok) throw new Error(`mail relay answered ${response.status}`);
  },
});
