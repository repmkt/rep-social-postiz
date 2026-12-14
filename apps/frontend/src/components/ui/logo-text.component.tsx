import React from 'react';

// REP Social: logo horizontal (símbolo + SOCIAL) nas versões grafite e branca.
// tema="auto" segue o tema da página; "escuro" força a versão branca.
export const LogoTextComponent = ({
  tema = 'auto',
}: {
  tema?: 'auto' | 'escuro' | 'claro';
}) => {
  if (tema !== 'auto') {
    return (
      <img
        src={tema === 'escuro' ? '/rep/rep-social-logo-branca.png' : '/rep/rep-social-logo.png'}
        alt="REP Social"
        className="h-[36px] w-auto self-start"
      />
    );
  }
  return (
    <>
      <img src="/rep/rep-social-logo.png" alt="REP Social" className="rep-so-claro h-[36px] w-auto self-start" />
      <img src="/rep/rep-social-logo-branca.png" alt="REP Social" className="rep-so-escuro h-[36px] w-auto self-start" />
    </>
  );
};
