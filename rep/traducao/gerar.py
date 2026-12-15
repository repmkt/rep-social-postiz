# gera rep/traducao/trechos-pt-br.json a partir do extrator (ast.json) e do dicionário de textos
import json, re, sys
from pathlib import Path
RAIZ = str(Path(__file__).resolve().parents[2])
ast = json.load(open(sys.argv[1]))
norm = lambda s: ' '.join(s.split())
dic = {norm(k): v for k, v in json.load(open(f'{RAIZ}/rep/traducao/textos-pt-br.json')).items()}
def js(q, s):
    if q == '`':
        return s.replace('\\', '\\\\').replace('`', '\\`').replace('${', '\\${')
    return s.replace('\\', '\\\\').replace(q, '\\' + q).replace('\n', '\\n')
saida, vistos = [], {}
for x in ast:
    novo = dic.get(norm(x['texto']))
    if not novo: continue
    b = x['bruto']
    if x['tipo'] == 'jsx':
        nucleo = b.strip()
        para_b = b.replace(nucleo, novo, 1)
    else:
        q = b[0]
        jsx_attr = x['de'].lstrip().split('=')[0].isidentifier() and '={' not in x['de'][:40] and x['de'].find('=') < x['de'].find(b) and '"' == q and ':' not in x['de'].split('=')[0]
        if jsx_attr and ('"' in novo or '\n' in novo):
            print('PULEI (aspas em atributo JSX):', x['arq'], novo, file=sys.stderr); continue
        para_b = q + (novo if jsx_attr else js(q, novo)) + q
    de = x['de']
    if b not in de: print('ERRO contexto', x, file=sys.stderr); continue
    k = (x['arq'], de)
    if k in vistos:  # mesmo trecho com mais de um texto (ex.: pergunta e botão do mesmo diálogo)
        item = vistos[k]
        if b in item['para']: item['para'] = item['para'].replace(b, para_b, 1)
        continue
    item = {'arq': x['arq'], 'de': de, 'para': de.replace(b, para_b, 1)}
    vistos[k] = item; saida.append(item)
# textos padrão em template literal (as chaves têm variável, por isso ficam no código)
manuais = [
 ('apps/frontend/src/components/launches/continue.integration.tsx', '`Your ${providerDisplayName} channel has been successfully connected. You can close this window now.`', '`Seu canal do ${providerDisplayName} foi conectado com sucesso. Você já pode fechar esta janela.`'),
 ('apps/frontend/src/components/launches/continue.integration.tsx', '`Select the ${providerDisplayName} page or account you want to connect.`', '`Selecione a página ou conta do ${providerDisplayName} que você quer conectar.`'),
 ('apps/frontend/src/components/launches/import-debug-post.modal.tsx', '`No ${parsed._debug.providerIdentifier} integrations found. Add one first.`', '`Nenhum canal de ${parsed._debug.providerIdentifier} encontrado. Adicione um antes.`'),
 ('apps/frontend/src/components/approved-apps/approved-apps.component.tsx', '`Are you sure you want to revoke access for ${app.oauthApp?.name}?`', '`Tem certeza de que deseja revogar o acesso de ${app.oauthApp?.name}?`'),
 ('apps/frontend/src/components/layout/logout.component.tsx', "${isGeneral ? ' Postiz' : ' Gitroom'}", "${' REP Social'}"),
 ('apps/frontend/src/components/layout/logout.component.tsx', "{isGeneral ? ' Postiz' : ' Gitroom'}", "{' REP Social'}"),
 ('apps/frontend/src/components/layout/top.menu.tsx', "name: 'Agent',", "name: 'Agente',"),
]
for a, d, p in manuais: saida.append({'arq': a, 'de': d, 'para': p})
json.dump(saida, open(f'{RAIZ}/rep/traducao/trechos-pt-br.json', 'w'), ensure_ascii=False, indent=1)
print(len(saida), 'trechos;', 'textos do dicionário sem uso:', [k for k in dic if not any(norm(x['texto']) == k for x in ast)])
