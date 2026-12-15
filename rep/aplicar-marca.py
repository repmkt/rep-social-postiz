#!/usr/bin/env python3
"""Aplica a marca REP Social sobre o código do Postiz.

Idempotente: pode rodar de novo depois de cada atualização do Postiz
(ver rep/atualizar.sh). Só usa a biblioteca padrão do Python.
Uso: python3 rep/aplicar-marca.py  (a partir da raiz do repositório)
"""
from __future__ import annotations

import colorsys
import json
import os
import re
import shutil
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
MARCA = RAIZ / "rep" / "marca"
FRONT = RAIZ / "apps" / "frontend"
LIBS = RAIZ / "libraries"
SRC = FRONT / "src"
PUBLIC = FRONT / "public"
SHARED = RAIZ / "libraries" / "react-shared-libraries" / "src"
LOCALES = SHARED / "translation" / "locales"

NOME = "REP Social"
FONTE_CODIGO = "https://github.com/repmkt/rep-social-postiz/tree/rep"

# Paleta REP (rep-design-system/tokens/rep-tokens.css)
VERDE = "#4A7A1E"        # verde bisturi: botões e destaques
VERDE_ESCURO = "#3D6619"  # hover e texto em foco no tema claro
VERDE_CLARO = "#8CC63F"   # destaque sobre fundo escuro
VERDE_FUNDO = "#F1F7E9"
GRAFITE = "#2E2E2E"

CORES = {
    # roxos do Postiz -> verdes REP
    "#612bd3": VERDE,
    "#612ad5": VERDE,
    "#7236f1": VERDE,
    "#7950f2": VERDE,
    "#8155dd": VERDE_CLARO,
    "#3900b2": VERDE_ESCURO,
    "#fc69ff": VERDE_CLARO,
    "#ebe8ff": VERDE_FUNDO,
    "#2d1b57": GRAFITE,
    "#d82d7e": VERDE_ESCURO,
}

alteracoes: list[str] = []


def escrever(caminho: Path, novo: str, antigo: str | None = None) -> None:
    if antigo is None:
        antigo = caminho.read_text(encoding="utf-8") if caminho.exists() else None
    if novo != antigo:
        caminho.write_text(novo, encoding="utf-8")
        alteracoes.append(str(caminho.relative_to(RAIZ)))


def trocar(caminho: Path, pares: list[tuple[str, str]], obrigatorio: bool = True) -> None:
    texto = caminho.read_text(encoding="utf-8")
    novo = texto
    for velho, troca in pares:
        if troca and troca in novo:
            continue  # já aplicado (o script roda de novo a cada atualização)
        if not troca and velho not in novo:
            continue  # remoção já aplicada
        if velho not in novo:
            if obrigatorio:
                sys.exit(f"ERRO: trecho não encontrado em {caminho.relative_to(RAIZ)}: {velho[:80]!r}")
            continue
        novo = novo.replace(velho, troca)
    escrever(caminho, novo, texto)


def arquivos_codigo(*bases: Path):
    for base in bases:
        for ext in ("*.tsx", "*.ts", "*.scss", "*.css"):
            yield from base.rglob(ext)


# 1) Assets: logos, ícones e fonte
def assets() -> None:
    # na raiz do public: o middleware (src/proxy.ts) só libera sem login os
    # arquivos da raiz; em subpasta o logo da tela de login sairia quebrado
    destino = PUBLIC
    for nome in ("rep-social-logo.png", "rep-social-logo-branca.png", "rep-social-simbolo.png", "rep-social-icon-512.png"):
        shutil.copyfile(MARCA / nome, destino / nome)
    shutil.copyfile(MARCA / "favicon.ico", PUBLIC / "favicon.ico")
    shutil.copyfile(MARCA / "favicon.png", PUBLIC / "favicon.png")
    shutil.copyfile(MARCA / "favicon.png", PUBLIC / "postiz-fav.png")
    shutil.copyfile(MARCA / "apple-icon.png", PUBLIC / "apple-icon.png")
    # foto do login: no repositório só um fundo preto (a foto do Magnific é licenciada e
    # não pode ir para o GitHub); a foto real entra por volume, ver rep/deploy
    shutil.copyfile(MARCA / "rep-social-login-fundo.jpg", PUBLIC / "rep-social-login-fundo.jpg")
    fonte = SRC / "fonts" / "outfit"
    fonte.mkdir(exist_ok=True)
    shutil.copyfile(MARCA / "Outfit.ttf", fonte / "Outfit.ttf")


# 2) Componentes de logo
LOGO_SIMBOLO = """'use client';

// REP Social: símbolo da REP no lugar do logo do Postiz (rep/aplicar-marca.py)
export const Logo = () => {
  return (
    <img
      src="/rep-social-simbolo.png"
      alt="REP Social"
      width={44}
      height={35}
      className="mt-[8px] min-w-[44px] object-contain"
    />
  );
};
"""

LOGO_TEXTO = """import React from 'react';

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
        src={tema === 'escuro' ? '/rep-social-logo-branca.png' : '/rep-social-logo.png'}
        alt="REP Social"
        className="h-[36px] w-auto self-start"
      />
    );
  }
  return (
    <>
      <img src="/rep-social-logo.png" alt="REP Social" className="rep-so-claro h-[36px] w-auto self-start" />
      <img src="/rep-social-logo-branca.png" alt="REP Social" className="rep-so-escuro h-[36px] w-auto self-start" />
    </>
  );
};
"""


def logos() -> None:
    escrever(SRC / "components" / "new-layout" / "logo.tsx", LOGO_SIMBOLO)
    escrever(SRC / "components" / "ui" / "logo-text.component.tsx", LOGO_TEXTO)
    for arq in arquivos_codigo(SRC):
        texto = arq.read_text(encoding="utf-8")
        novo = texto.replace("'/postiz.svg'", "'/rep-social-simbolo.png'").replace('"/postiz.svg"', '"/rep-social-simbolo.png"')
        escrever(arq, novo, texto)


# 3) Tela de login com a cara da REP
def login() -> None:
    caminho = SRC / "app" / "(app)" / "auth" / "layout.tsx"
    texto = caminho.read_text(encoding="utf-8")
    novo = texto.replace("<LogoTextComponent />", '<LogoTextComponent tema="escuro" />')
    novo = re.sub(
        r'<div className="text-\[36px\] flex-1 pt-\[88px\] hidden lg:flex flex-col items-center">.*?<TestimonialComponent />\s*</div>',
        """<div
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
        </div>""".replace("FONTE_CODIGO", FONTE_CODIGO),
        novo,
        flags=re.S,
    )
    if "Calendário, aprovação e agendamento" not in novo:
        sys.exit("ERRO: bloco de depoimentos do login não encontrado (o Postiz mudou o layout?)")
    # crédito AGPL no cartão do formulário: visível em qualquer tela, inclusive celular
    credito = """            <div className="flex">{children}</div>
            <div className="text-[12px] text-[#85857E]">
              REP Performance Digital · baseado no Postiz (AGPL-3.0) ·{' '}
              <a className="underline" href="FONTE_CODIGO" target="_blank" rel="noreferrer">
                código-fonte
              </a>
            </div>""".replace("FONTE_CODIGO", FONTE_CODIGO)
    if "código-fonte" not in novo:
        if '            <div className="flex">{children}</div>' not in novo:
            sys.exit("ERRO: cartão do formulário de login não encontrado")
        novo = novo.replace('            <div className="flex">{children}</div>', credito, 1)
    novo = novo.replace(
        "import { TestimonialComponent } from '@gitroom/frontend/components/auth/testimonial.component';\n", ""
    )
    novo = novo.replace("bg-[#0E0E0E]", "bg-[#1F1F1F]").replace("bg-[#1A1919]", "bg-[#2E2E2E]")
    escrever(caminho, novo, texto)


# 4) Nome nos títulos e textos
def nome() -> None:
    padroes = [
        (re.compile(r"\$\{isGeneralServerSide\(\) \? 'Postiz Calendar' : 'Gitroom Launches'\}"), f"{NOME} · Calendário"),
        (re.compile(r"\$\{isGeneralServerSide\(\) \? 'Postiz' : 'Gitroom'\}"), NOME),
        (re.compile(r"isGeneralServerSide\(\) \? 'Postiz' : 'Gitroom'"), f"'{NOME}'"),
        (re.compile(r"isGeneral \? 'Postiz' : 'Gitroom'"), f"'{NOME}'"),
        (re.compile(r"'Postiz - Agent'"), f"'{NOME} · Agente'"),
    ]
    for arq in arquivos_codigo(SRC):
        texto = arq.read_text(encoding="utf-8")
        novo = texto
        for rx, troca in padroes:
            novo = rx.sub(troca, novo)
        escrever(arq, novo, texto)
    # textos traduzidos: troca só nos valores, linha a linha, sem reformatar o JSON
    linha_rx = re.compile(r'^(\s*"[^"]+":\s*")(.*)$')
    for arq in LOCALES.glob("*/translation.json"):
        texto = arq.read_text(encoding="utf-8")
        linhas = []
        for linha in texto.split("\n"):
            m = linha_rx.match(linha)
            if m:
                linha = m.group(1) + re.sub(r"\bPostiz\b", NOME, m.group(2))
            linhas.append(linha)
        novo = "\n".join(linhas)
        json.loads(novo)  # garante que continua válido
        escrever(arq, novo, texto)


# 5) Cores
HEX_RX = re.compile(r"#[0-9a-fA-F]{6}\b")


def verde_equivalente(hexa: str) -> str:
    """Roxo do Postiz (matiz 250 a 275) vira o verde REP de luminosidade parecida.

    Fica de fora o índigo de marcas de terceiros (Stripe, Mastodon, matiz < 250).
    """
    explicita = CORES.get(hexa.lower())
    if explicita:
        return explicita
    r, g, b = (int(hexa[i:i + 2], 16) / 255 for i in (1, 3, 5))
    matiz, luz, sat = colorsys.rgb_to_hls(r, g, b)
    if not (250 <= matiz * 360 <= 275 and sat > 0.35):
        return hexa
    if luz < 0.35:
        return "#23331A"
    if luz < 0.55:
        return VERDE
    if luz < 0.68:
        return "#6B9E2F"
    if luz < 0.82:
        return VERDE_CLARO
    if luz < 0.9:
        return "#DCEBC8"
    return VERDE_FUNDO


def cores() -> None:
    svgs = [p for p in PUBLIC.glob("*.svg")]
    for arq in list(arquivos_codigo(SRC, SHARED)) + svgs:
        # paletas das redes (ex.: fundos de post do Facebook) são dados das
        # plataformas, não a marca do Postiz: ficam como estão
        if "/providers/" in arq.as_posix():
            continue
        texto = arq.read_text(encoding="utf-8")
        novo = HEX_RX.sub(lambda m: verde_equivalente(m.group(0)), texto)
        escrever(arq, novo, texto)
    # tema claro no papel da REP + utilitários de logo por tema
    scss = SRC / "app" / "colors.scss"
    texto = scss.read_text(encoding="utf-8")
    novo = texto
    claro = {
        "--new-bgColor: #f0f2f4;": "--new-bgColor: #F4F2ED;",
        "--new-bgColorInner: #ffffff;": "--new-bgColorInner: #FCFBF8;",
        "--new-settings: #eceef1;": "--new-settings: #ECE9E2;",
        "--new-btn-simple: #eceef1;": "--new-btn-simple: #ECE9E2;",
        "--new-box-hover: #f4f6f8;": "--new-box-hover: #F1F7E9;",
        "--new-textColor: 14 14 14;": "--new-textColor: 46 46 46;",
    }
    for velho, troca in claro.items():
        novo = novo.replace(velho, troca)
    if "rep-so-claro" not in novo:
        novo += """
/* REP Social: logo certo para cada tema (rep/aplicar-marca.py) */
.dark .rep-so-claro,
.light .rep-so-escuro {
  display: none;
}
"""
    escrever(scss, novo, texto)


# 6) Tema claro como padrão, fonte Outfit e português como idioma padrão
def padroes() -> None:
    for arq in arquivos_codigo(SRC, SHARED):
        texto = arq.read_text(encoding="utf-8")
        novo = texto.replace("useCookie('mode', 'dark')", "useCookie('mode', 'light')")
        novo = novo.replace("'dark text-primary !bg-primary'", "'light text-primary !bg-primary'")
        escrever(arq, novo, texto)
    fonte = SRC / "fonts" / "plus-jakarta-sans" / "plus.jakarta.sans.font.ts"
    escrever(
        fonte,
        """import localFont from 'next/font/local';

// REP Social: Outfit (fonte oficial da REP) no lugar da Plus Jakarta Sans.
// O nome da variável fica igual para não mexer nos imports do Postiz.
export const jakartaSans = localFont({
  src: [{ path: '../outfit/Outfit.ttf', weight: '100 900', style: 'normal' }],
});
""",
    )
    i18n = SHARED / "translation" / "i18n.config.ts"
    texto = i18n.read_text(encoding="utf-8")
    if "export const fallbackLng = 'pt';" not in texto:
        trocar(i18n, [("export const fallbackLng = 'en';", "export const fallbackLng = 'pt';"), ("  'pt',\n", "  'en',\n")])


# 7) Cadastro fechado, mas convite funciona
# No Postiz, DISABLE_REGISTRATION=true bloqueia também quem recebeu convite da
# equipe. Aqui o cadastro passa quando há convite válido: o cookie "org" é um
# JWT assinado com prazo, conferido no backend por getOrgFromCookie().
def convites() -> None:
    servico = RAIZ / "apps" / "backend" / "src" / "services" / "auth" / "auth.service.ts"
    trocar(
        servico,
        [
            (
                """        if (!(await this.canRegister(provider))) {
          throw new Error('Registration is disabled');
        }

        const create = await this._organizationService.createOrgAndUser(""",
                """        // REP Social: com o cadastro fechado, só passa quem tem convite válido
        // (JWT assinado, no prazo) emitido para este mesmo e-mail. Como o e-mail
        // é único, o mesmo convite não cria uma segunda conta.
        const conviteEmail =
          addToOrg && typeof addToOrg !== 'boolean'
            ? (addToOrg as { email?: string }).email
            : undefined;
        const convidado =
          !!conviteEmail &&
          conviteEmail.toLowerCase() === body.email.toLowerCase();
        if (!convidado && !(await this.canRegister(provider))) {
          throw new Error('Registration is disabled');
        }
        // convite já aceito não cria conta nova (nem órfã, fora da equipe)
        if (
          convidado &&
          (await this._organizationService.conviteJaUsado(
            (addToOrg as { id: string }).id
          ))
        ) {
          throw new Error('Este convite já foi usado');
        }

        const create = await this._organizationService.createOrgAndUser(""",
            )
        ],
    )
    pagina = SRC / "app" / "(app)" / "auth" / "page.tsx"
    trocar(
        pagina,
        [
            (
                "import { internalFetch } from '@gitroom/helpers/utils/internal.fetch';\n",
                "import { internalFetch } from '@gitroom/helpers/utils/internal.fetch';\nimport { cookies } from 'next/headers';\n",
            ),
            (
                "  if (process.env.DISABLE_REGISTRATION === 'true') {\n    const canRegister",
                "  // REP Social: quem chegou por convite (cookie org) pode se cadastrar;\n  // o backend confere a assinatura e o prazo do convite\n  const convite = !!(await cookies()).get('org')?.value;\n  if (process.env.DISABLE_REGISTRATION === 'true' && !convite) {\n    const canRegister",
            ),
        ],
    )

    # serviço e repositório: consulta se o convite já foi aceito (mesma regra do addUserToOrg)
    trocar(
        RAIZ / "libraries" / "nestjs-libraries" / "src" / "database" / "prisma" / "organizations" / "organization.service.ts",
        [(
            "  addUserToOrg(\n",
            "  // REP Social: usado no cadastro por convite (auth.service)\n  conviteJaUsado(id: string) {\n    return this._organizationRepository.conviteJaUsado(id);\n  }\n\n  addUserToOrg(\n",
        )],
    )
    trocar(
        RAIZ / "libraries" / "nestjs-libraries" / "src" / "database" / "prisma" / "organizations" / "organization.repository.ts",
        [(
            "  async addUserToOrg(\n",
            "  // REP Social: o convite é marcado em user.inviteId quando aceito (ver addUserToOrg)\n  async conviteJaUsado(id: string) {\n    return !!(await this._user.model.user.findFirst({\n      where: { inviteId: id },\n      select: { id: true },\n    }));\n  }\n\n  async addUserToOrg(\n",
        )],
    )
    # quem já tem conta também só aceita convite emitido para o próprio e-mail
    # (no login com convite e no join-org com sessão aberta)
    trocar(
        servico,
        [(
            """      const addedOrg =
        addToOrg && typeof addToOrg !== 'boolean'
          ? await this._organizationService.addUserToOrg(""",
            """      // REP Social: convite só vale para o e-mail convidado
      const addedOrg =
        addToOrg &&
        typeof addToOrg !== 'boolean' &&
        (addToOrg as { email?: string }).email?.toLowerCase() ===
          user.email.toLowerCase()
          ? await this._organizationService.addUserToOrg(""",
        )],
    )
    trocar(
        RAIZ / "apps" / "backend" / "src" / "api" / "routes" / "users.controller.ts",
        [(
            """    const getOrgFromCookie = this._authService.getOrgFromCookie(org);

    if (!getOrgFromCookie) {
      return response.status(200).json({ id: null });
    }""",
            """    const getOrgFromCookie = this._authService.getOrgFromCookie(org);

    // REP Social: convite só vale para o e-mail convidado
    if (
      !getOrgFromCookie ||
      getOrgFromCookie.email?.toLowerCase() !== user.email?.toLowerCase()
    ) {
      return response.status(200).json({ id: null });
    }""",
        )],
    )
    trocar(
        servico,
        [(
            """    const addedOrg =
      addToOrg && typeof addToOrg !== 'boolean'
        ? await this._organizationService.addUserToOrg(""",
            """    // REP Social: convite só vale para o e-mail convidado (login por provedor)
    const addedOrg =
      addToOrg &&
      typeof addToOrg !== 'boolean' &&
      !!user.email &&
      (addToOrg as { email?: string }).email?.toLowerCase() ===
        user.email.toLowerCase()
        ? await this._organizationService.addUserToOrg(""",
        )],
    )
    # convite por link também exige o e-mail da pessoa (o cadastro confere o e-mail)
    trocar(
        RAIZ / "libraries" / "nestjs-libraries" / "src" / "dtos" / "settings" / "add.team.member.dto.ts",
        [("  @ValidateIf((o) => o.sendEmail)\n", ""), ("  ValidateIf,\n", "")],
    )
    # marca anterior (até rep3) deixava label="Email"
    trocar(SRC / "components" / "settings" / "teams.component.tsx",
           [('            label="Email"\n            placeholder', '            label="E-mail"\n            placeholder')],
           obrigatorio=False)
    trocar(
        SRC / "components" / "settings" / "teams.component.tsx",
        [(
            """          {sendEmail && (
            <Input
              label="Email"
              placeholder={t('enter_email', 'Enter email')}
              name="email"
            />
          )}""",
            """          {/* REP Social: e-mail sempre obrigatório, o convite só vale para ele */}
          <Input
            label="E-mail"
            placeholder={t('enter_email', 'Enter email')}
            name="email"
          />""",
        )],
    )


# 8) Login só com e-mail e senha (sem Google nem "Cadastrar-se") e bandeira do Brasil
def login_e_idioma() -> None:
    login = SRC / "components" / "auth" / "login.tsx"
    texto = login.read_text(encoding="utf-8")
    novo = texto
    marcador = "{/* REP Social: provedores externos só com OIDC configurado */}"
    if marcador not in novo:
        inicio = novo.find("          <div className=\"text-[14px] mt-[32px] mb-[12px]\">")
        abre_col = novo.find("          <div className=\"flex flex-col\">\n", inicio)
        campos = novo.find("            <div className=\"flex flex-col gap-[12px]\">", abre_col)
        if min(inicio, abre_col, campos) < 0:
            sys.exit("ERRO: bloco de provedores do login não encontrado (o Postiz mudou o login?)")
        continuar = novo[inicio:abre_col]
        provedores = novo[abre_col + len("          <div className=\"flex flex-col\">\n"):campos]
        novo = (
            novo[:inicio]
            + "          <div className=\"flex flex-col\">\n"
            + f"            {marcador}\n"
            + "            {genericOauth && (\n              <>\n"
            + continuar
            + provedores
            + "              </>\n            )}\n"
            + novo[campos:]
        )
    novo = re.sub(
        r"\n\s*<p className=\"mt-4 text-sm\">\s*\{t\('don_t_have_an_account'.*?</p>",
        "",
        novo,
        flags=re.S,
    )
    escrever(login, novo, texto)
    trocar(
        SRC / "components" / "layout" / "language.component.tsx",
        [(
            "  if (languageCode === 'en') return 'GB';\n",
            "  if (languageCode === 'en') return 'GB';\n  if (languageCode === 'pt') return 'BR';\n",
        )],
    )


# 9) Depois do login: a versão no rodapé do calendário leva ao código-fonte (AGPL §13)
def versao_com_fonte() -> None:
    trocar(
        SRC / "components" / "launches" / "launches.component.tsx",
        [(
            """              <div>
                {process.env.NEXT_PUBLIC_VERSION
                  ? process.env.NEXT_PUBLIC_VERSION
                  : ''}
              </div>""",
            """              <a
                href="FONTE_CODIGO"
                target="_blank"
                rel="noreferrer"
                title="Código-fonte do REP Social (AGPL-3.0)"
                className="hover:underline"
              >
                {process.env.NEXT_PUBLIC_VERSION
                  ? process.env.NEXT_PUBLIC_VERSION
                  : ''}{' '}
                · código-fonte
              </a>""".replace("FONTE_CODIGO", FONTE_CODIGO),
        )],
    )


# 13) Login sem os rótulos acima dos campos (o placeholder já diz o que é; aprovado em 14/12/2026)
def login_sem_rotulos() -> None:
    campo = "                <Input\n                  label=\"{}\"\n                  {}=\"{}\""
    trocar(
        SRC / "components" / "auth" / "login.tsx",
        [
            (campo.format("Email", "translationKey", "label_email"), campo.format("", "aria-label", "E-mail")),
            (campo.format("Password", "translationKey", "label_password"), campo.format("", "aria-label", "Senha")),
        ],
    )


# 14) A foto licenciada do login (rep/deploy/privado) nunca entra na imagem Docker
def dockerignore() -> None:
    arq = RAIZ / ".dockerignore"
    texto = arq.read_text(encoding="utf-8")
    if "rep/deploy/privado/" not in texto:
        escrever(arq, texto.rstrip("\n") + "\n# REP Social: foto licenciada, entra só por volume\nrep/deploy/privado/\n", texto)


# 15) Tudo em português do Brasil (pedido do Aloisio em 15/12/2026):
#     chaves que faltavam no pt (rep/traducao/chaves-pt-br.json) e textos escritos
#     direto no código (rep/traducao/trechos-pt-br.json, gerado sobre a árvore já
#     com a marca; cada trecho inclui o atributo ou a propriedade para não tocar em valores)
def traducao() -> None:
    pasta = RAIZ / "rep" / "traducao"
    arq = LOCALES / "pt" / "translation.json"
    texto = arq.read_text(encoding="utf-8")
    dados = json.loads(texto)
    dados.update(json.loads((pasta / "chaves-pt-br.json").read_text(encoding="utf-8")))
    escrever(arq, json.dumps(dados, ensure_ascii=False, indent=2) + "\n", texto)
    faltou = []
    por_arquivo: dict[str, list[dict]] = {}
    for item in json.loads((pasta / "trechos-pt-br.json").read_text(encoding="utf-8")):
        por_arquivo.setdefault(item["arq"], []).append(item)
    for rel, itens in por_arquivo.items():
        caminho = RAIZ / rel
        if not caminho.is_file():
            faltou.append(rel)
            continue
        antigo = caminho.read_text(encoding="utf-8")
        novo = antigo
        for item in itens:
            if item["de"] in novo:
                novo = novo.replace(item["de"], item["para"])
            elif item["para"] not in novo:
                faltou.append(f"{rel}: {item['de'][:60]!r}")
        escrever(caminho, novo, antigo)
    if faltou:
        # o Postiz mudou esses textos: o resto segue traduzido; rode o extrator de novo
        print(f"AVISO: {len(faltou)} trechos de tradução não encontrados:", *faltou[:15], sep="\n  ")


# 16) E-mails e avisos do servidor em português (pedido do Aloisio em 15/12/2026):
#     ativação, senha, convite, papel na equipe, avisos de publicação e rodapé do e-mail.
def traducao_servidor() -> None:
    auth = RAIZ / "apps/backend/src/services/auth/auth.service.ts"
    trocar(auth, [
        ("'Activate your account',\n          `Click <a href=\"${process.env.FRONTEND_URL}/auth/activate/${obj.jwt}\">here</a> to activate your account`",
         "'Ative sua conta no REP Social',\n          `<a href=\"${process.env.FRONTEND_URL}/auth/activate/${obj.jwt}\">Clique aqui</a> para ativar sua conta.`"),
        ("'Activate your account',\n      `Click <a href=\"${process.env.FRONTEND_URL}/auth/activate/${jwt}\">here</a> to activate your account`",
         "'Ative sua conta no REP Social',\n      `<a href=\"${process.env.FRONTEND_URL}/auth/activate/${jwt}\">Clique aqui</a> para ativar sua conta.`"),
        ("'Reset your password',\n      `You have requested to reset your password. <br />Click <a href=\"${process.env.FRONTEND_URL}/auth/forgot/${resetValues}\">here</a> to reset your password<br />The link will expire in 20 minutes`",
         "'Redefina sua senha do REP Social',\n      `Recebemos um pedido para redefinir sua senha.<br /><a href=\"${process.env.FRONTEND_URL}/auth/forgot/${resetValues}\">Clique aqui</a> para criar uma nova senha.<br />O link vale por 20 minutos.`"),
    ])
    org = LIBS / "nestjs-libraries/src/database/prisma/organizations/organization.service.ts"
    trocar(org, [
        ("`${user.name || user.email} invited you to join \"${org.name}\"`",
         "`${user.name || user.email} convidou você para a equipe \"${org.name}\" no REP Social`"),
        ("`${inviter} has invited you to join the \"${org.name}\" team.<br /><a href=\"${url}\">Accept the invitation</a> to get started.<br />The link will expire in 2 days.`",
         "`${inviter} convidou você para a equipe \"${org.name}\" no REP Social.<br /><a href=\"${url}\">Aceite o convite</a> para começar.<br />O link vale por 2 dias.`"),
        ("'Your role has been changed',\n        `Your role in the organization \"${org.name}\" has been changed to ${\n          role === 'ADMIN' ? 'Admin' : 'User'\n        }.`",
         "'Seu papel na equipe mudou',\n        `Seu papel na equipe \"${org.name}\" agora é ${\n          role === 'ADMIN' ? 'Administrador' : 'Usuário'\n        }.`"),
    ])
    usuarios = LIBS / "nestjs-libraries/src/database/prisma/users/users.service.ts"
    trocar(usuarios, [
        ("'Your Postiz login was changed',\n              `An administrator changed the login for your Postiz account. ` +\n                `You can now sign in using ${account.email}. ` +\n                `Your subscription and plan were not changed by this switch — ` +\n                `if you intended to cancel a subscription, please do that ` +\n                `separately from your billing settings.`",
         "'Seu acesso ao REP Social mudou',\n              `Um administrador alterou o acesso da sua conta no REP Social. ` +\n                `Agora você entra com ${account.email}. ` +\n                `Sua assinatura e seu plano não mudaram com essa troca; ` +\n                `se a ideia era cancelar uma assinatura, faça isso ` +\n                `separadamente nas configurações de cobrança.`"),
    ])
    envio = LIBS / "nestjs-libraries/src/services/email.service.ts"
    trocar(envio, [
        ("You can change your notification preferences in your <a href=\"${settingsUrl}\">account settings.</a>",
         "Você pode mudar as preferências de notificação nas <a href=\"${settingsUrl}\">configurações da conta</a>."),
    ])
    canais = LIBS / "nestjs-libraries/src/database/prisma/integrations/integration.service.ts"
    trocar(canais, [
        ("`Could not refresh your ${integration.providerIdentifier} channel`,\n      `Could not refresh your ${integration.providerIdentifier} channel ${err}. Please go back to the system and connect it again ${process.env.FRONTEND_URL}/launches`",
         "`Não foi possível renovar o acesso ao canal ${integration.providerIdentifier}`,\n      `Não foi possível renovar o acesso ao canal ${integration.providerIdentifier} ${err}. Entre no REP Social e conecte o canal de novo: ${process.env.FRONTEND_URL}/launches`"),
    ])
    automacao = LIBS / "nestjs-libraries/src/database/prisma/automations/automation.service.ts"
    trocar(automacao, [
        ("`An automation failed on ${plain(storableText(name, 200))}`,\n      `An automation failed on ${plain(storableText(name, 200))}: ${plain(",
         "`Uma automação falhou em ${plain(storableText(name, 200))}`,\n      `Uma automação falhou em ${plain(storableText(name, 200))}: ${plain("),
    ])
    # Os workflows do Temporal não podem mudar (regra do Postiz): os avisos que eles
    # geram em inglês são traduzidos na entrada do NotificationService, e o assunto
    # do resumo de notificações no envio do e-mail.
    trocar(envio, [
        ("    if (to.indexOf('@') === -1) {\n      return;\n    }\n\n    if (!process.env.EMAIL_FROM_ADDRESS || !process.env.EMAIL_FROM_NAME) {\n      console.log(\n        'Email sender information not found in environment variables'\n      );\n      return;\n    }\n\n    const settingsUrl",
         "    if (to.indexOf('@') === -1) {\n      return;\n    }\n\n    if (!process.env.EMAIL_FROM_ADDRESS || !process.env.EMAIL_FROM_NAME) {\n      console.log(\n        'Email sender information not found in environment variables'\n      );\n      return;\n    }\n\n    // REP Social: assunto do resumo de notificações (vem do workflow em inglês)\n    subject = subject.replace('[Postiz] Your latest notifications', '[REP Social] Suas últimas notificações');\n\n    const settingsUrl"),
    ])
    avisos = LIBS / "nestjs-libraries/src/database/prisma/notifications/notification.service.ts"
    trocar(avisos, [
        ("    type: NotificationType = 'success'\n  ) {\n    await this._notificationRepository.createNotification(orgId, message);",
         "    type: NotificationType = 'success'\n  ) {\n    subject = this.emPortugues(subject);\n    message = this.emPortugues(message);\n    await this._notificationRepository.createNotification(orgId, message);"),
        ("  async sendEmailsToOrg(",
         """  // REP Social: avisos gerados em inglês pelos workflows de publicação
  private emPortugues(texto: string) {
    const avisos: [RegExp, string][] = [
      [/^We couldn't post to (.+?) for (.+?) because you need to reconnect it\\. Please enable it and try again\\.$/s, 'Não foi possível publicar no $1 de $2 porque o canal precisa ser reconectado. Reconecte o canal e tente de novo.'],
      [/^We couldn't post to (.+?) for (.+?) because it's disabled\\. Please enable it and try again\\.$/s, 'Não foi possível publicar no $1 de $2 porque o canal está desativado. Ative o canal e tente de novo.'],
      [/^We couldn't post to (.+?) for (.+)$/s, 'Não foi possível publicar no $1 de $2'],
      [/^We couldn't confirm your post on (.+)$/s, 'Não foi possível confirmar seu post no $1'],
      [/^Your post was sent to (.+?), but we couldn't confirm it was published\\. Please check your (.+?) account before posting again to avoid duplicates\\.$/s, 'Seu post foi enviado ao $1, mas não conseguimos confirmar a publicação. Confira a conta $2 antes de publicar de novo, para evitar post duplicado.'],
      [/^Error posting comments on (.+?) for (.+)$/s, 'Erro ao publicar os comentários no $1 de $2'],
      [/^Error posting on (.+?) for (.+)$/s, 'Erro ao publicar no $1 de $2'],
      [/^An error occurred while posting comments on ([^:]+)/, 'Ocorreu um erro ao publicar os comentários no $1'],
      [/^An error occurred while posting on ([^:]+)/, 'Ocorreu um erro ao publicar no $1'],
      [/^Your post has been published on (.+?) at (.+)$/s, 'Seu post foi publicado no $1: $2'],
      [/^Your post has been published on (.+)$/s, 'Seu post foi publicado no $1'],
    ];
    for (const [padrao, traducao] of avisos) {
      if (padrao.test(texto)) {
        return texto.replace(padrao, traducao);
      }
    }
    return texto;
  }

  async sendEmailsToOrg("""),
    ])


def main() -> None:
    if not (FRONT / "src").is_dir():
        sys.exit("ERRO: rode a partir de um checkout do Postiz (apps/frontend/src não encontrado)")
    assets()
    logos()
    login()
    nome()
    cores()
    padroes()
    convites()
    login_e_idioma()
    login_sem_rotulos()
    dockerignore()
    versao_com_fonte()
    if not os.environ.get("REP_SEM_TRADUCAO"):  # usado só para gerar rep/traducao/trechos-pt-br.json
        traducao()
        traducao_servidor()
    print(f"Marca REP Social aplicada: {len(set(alteracoes))} arquivos alterados.")


if __name__ == "__main__":
    main()
