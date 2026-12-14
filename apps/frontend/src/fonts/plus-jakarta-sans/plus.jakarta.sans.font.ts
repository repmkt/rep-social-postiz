import localFont from 'next/font/local';

// REP Social: Outfit (fonte oficial da REP) no lugar da Plus Jakarta Sans.
// O nome da variável fica igual para não mexer nos imports do Postiz.
export const jakartaSans = localFont({
  src: [{ path: '../outfit/Outfit.ttf', weight: '100 900', style: 'normal' }],
});
