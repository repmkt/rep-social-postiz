import { getT } from '@gitroom/react/translation/get.translation.service.backend';

export const dynamic = 'force-dynamic';
import { ReactNode } from 'react';
import loadDynamic from 'next/dynamic';
import { AttributionComponent } from '@gitroom/frontend/components/auth/attribution.component';
import { LogoTextComponent } from '@gitroom/frontend/components/ui/logo-text.component';
import { MantineWrapper } from '@gitroom/react/helpers/mantine.wrapper';
import { Toaster } from '@gitroom/react/toaster/toaster';
const ReturnUrlComponent = loadDynamic(() => import('./return.url.component'));
export default async function AuthLayout({
  children,
}: {
  children: ReactNode;
}) {
  const t = await getT();

  return (
    <MantineWrapper>
      <Toaster />
      <div className="bg-[#1F1F1F] flex flex-1 p-[12px] gap-[12px] min-h-screen w-screen text-white">
        {/*<style>{`html, body {overflow-x: hidden;}`}</style>*/}
        <ReturnUrlComponent />
        <AttributionComponent />
        <div className="flex flex-col py-[40px] px-[20px] flex-1 lg:w-[600px] lg:flex-none rounded-[12px] text-white p-[12px] bg-[#2E2E2E]">
          <div className="w-full max-w-[440px] mx-auto justify-center gap-[20px] h-full flex flex-col text-white">
            <LogoTextComponent tema="escuro" />
            <div className="flex">{children}</div>
            <div className="text-[12px] text-[#85857E]">
              REP Performance Digital · baseado no Postiz (AGPL-3.0) ·{' '}
              <a className="underline" href="https://github.com/repmkt/rep-social-postiz/tree/rep" target="_blank" rel="noreferrer">
                código-fonte
              </a>
            </div>
          </div>
        </div>
        <div
          className="flex-1 hidden lg:flex flex-col justify-start rounded-[12px] overflow-hidden pt-[88px] px-[64px] gap-[20px] bg-black bg-no-repeat"
          style={{
            backgroundImage: "url('/rep-social-login-fundo.jpg')",
            backgroundPosition: '75% 100%',
            backgroundSize: 'auto 74%',
          }}
        >
          <div className="text-[clamp(30px,2.6vw,44px)] leading-[1.15] font-[600] max-w-[560px]">
            Planejamento e publicação das redes sociais dos clientes da{' '}
            <span className="text-[#8CC63F]">REP</span>.
          </div>
          <div className="text-[18px] text-[#D6D6CF] max-w-[560px]">
            Calendário, aprovação e agendamento de posts em um só lugar.
          </div>
        </div>
      </div>
    </MantineWrapper>
  );
}
