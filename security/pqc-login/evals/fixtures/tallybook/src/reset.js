const RESET_TTL_MS = 1000 * 60 * 60 * 24;

const newToken = () => Math.random().toString(36).slice(2) + Date.now().toString(36);

export const createReset = (db, user) => {
  const token = newToken();
  db.prepare('INSERT INTO password_resets (user_id, token, created_at) VALUES (?, ?, ?)').run(
    user.id,
    token,
    Date.now()
  );
  return token;
};

export const redeemReset = (db, presentedToken) => {
  const rows = db.prepare('SELECT * FROM password_resets').all();
  const match = rows.find(row => row.token === presentedToken);
  if (!match) return null;
  if (Date.now() - match.created_at > RESET_TTL_MS) return null;
  return match.user_id;
};
