import {
  changeIdentities,
  hashPassword,
  usernameSchema,
} from '../src/server/auth/registry.ts';

const command = process.argv[2];
const username = usernameSchema.parse(process.argv[3]);
if (command === 'create-admin') {
  process.stdin.setEncoding('utf8');
  let password = '';
  for await (const chunk of process.stdin) {
    password += chunk;
    if (password.length > 130) throw new Error('Password input is too long.');
  }
  const hash = await hashPassword(password.replace(/\r?\n$/, ''));
  await changeIdentities((state) => {
    if (
      state.users.some((user) => user.username === username) ||
      state.invitations.some((invitation) => invitation.username === username)
    ) {
      throw new Error('Username is already assigned.');
    }
    state.users.push({
      username,
      hash,
      actor: { role: 'ADMIN' },
      disabled: false,
    });
  });
} else if (command === 'disable') {
  await changeIdentities((state) => {
    const account = state.users.find((user) => user.username === username);
    if (!account) throw new Error('Account is unavailable.');
    account.disabled = true;
  });
} else {
  throw new Error('Use create-admin or disable.');
}
console.log('Identity registry updated.');
