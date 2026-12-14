# REP Social

Versão do [Postiz](https://github.com/gitroomhq/postiz-app) com a marca da **REP Performance Digital**, usada pela equipe de social da REP para planejar e agendar posts. Endereço: https://social.reptools.com.br (também no menu do REP Tools).

O código do Postiz segue sob a licença **AGPL-3.0** (arquivo `LICENSE` na raiz). Este repositório é público justamente para cumprir a licença: quem usa a versão modificada pela rede tem acesso ao código dela.

## O que muda em relação ao Postiz

Tudo vem do script `rep/aplicar-marca.py`, que roda sobre uma versão oficial do Postiz e pode ser reaplicado a cada atualização:

- Logo REP Social (símbolo da REP + SOCIAL, no padrão do REP Tools e do REP Insights), ícones e favicon (`rep/marca/`).
- Nome "REP Social" nos títulos das páginas e nos textos traduzidos.
- Roxo do Postiz trocado pelos verdes da REP; tema claro com o papel da REP e como padrão.
- Fonte Outfit (fonte oficial da REP).
- Português como idioma padrão.
- Tela de login com a mensagem da REP e o link do código-fonte.

O logo é gerado por `rep/marca/gerar_logo.py` (Barlow Condensed Bold, mesma fonte do "TOOLS" do REP Tools, com o símbolo oficial).

## Rodar na VPS

```bash
rep/deploy/subir.sh v2.26.4-rep1        # sobe ou atualiza os containers
```

- Segredos: `~/.rep-server/rep-social.env` (fora do repositório).
- Configuração pública: `rep/deploy/publico.env`.
- O app escuta só em `127.0.0.1:4007`; o nginx da VPS publica `social.reptools.com.br` com HTTPS.

## Atualizar o Postiz

```bash
rep/atualizar.sh v2.27.0 1              # nova versão do Postiz + marca REP + imagem rep-social:v2.27.0-rep1
rep/deploy/subir.sh v2.27.0-rep1
```

## Foto do login

A foto do painel direito do login vem do Magnific (licença da REP) e **não pode ir para o GitHub**.
O repositório leva só um fundo preto (`rep/marca/rep-social-login-fundo.jpg`). A foto real fica em
`rep/deploy/privado/rep-social-login-fundo.jpg` (fora do git e do contexto do Docker) e entra no
container por volume. Para trocar: `cp nova.jpg rep/deploy/privado/rep-social-login-fundo.jpg`
(use `cp`, não `mv`) e `docker restart rep-social`. Sem a foto, `subir.sh` usa o fundo preto.

## E-mail

`EMAIL_PROVIDER=resend` (remetente `no-reply@envios.rep-mkt.com.br`). Com e-mail ligado, conta nova
criada por convite só entra depois de clicar no link de ativação. Pendente (P2 da revisão Codex,
comportamento do Postiz): se o Resend falhar, o erro fica só no log (`docker logs rep-social`) e a
pessoa não recebe a ativação; depois de ativar, ela pode cair primeiro na organização pessoal e
precisa trocar para "REP Performance Digital" no seletor de organização.
