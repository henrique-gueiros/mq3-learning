"""Uso, de dentro de ml/: python reports/producao_0312_recalculo.py

Recalcula com a configuração do modelo de produção (03/12) as tabelas do relatório."""
import json, sys
from dataclasses import replace
from pathlib import Path
import numpy as np, pandas as pd
ML = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ML))
from src.train import model_specs, fit_with_search, compute_metrics
from src.data_io import read_session_csv
from src.features import assign_phases, compute_features
from src.paths import ProjectPaths

P = ProjectPaths(ML)
meta = json.loads((ML/'models/sob_efeito.json').read_text())
COLS = meta['features']
PROD = {k: [v] for k, v in meta['best_params'].items()}
spec = replace(model_specs(42)['random_forest'], grid=PROD)
tr = pd.read_csv(P.train); te = pd.read_csv(P.test)
D = pd.concat([tr, te], ignore_index=True)
LAB = ['sem_efeito', 'sob_efeito']

def fit(df):
    m, _ = fit_with_search(spec, df[COLS], df['target'].astype(str), df['session_file'].astype(str), 3, 'f1_macro')
    return m

ANTES = {'leituras_bebida1.csv','leituras_bebida2.csv','leituras_bebida3.csv','leituras_conversa1.csv','leituras_listerine.csv','leituras_perfume.csv','leituras_ambiente.csv'}
BEB05 = {'leituras_bebida1.csv','leituras_bebida2.csv','leituras_bebida3.csv'}
P_FILES = sorted(f for f in D.session_file.unique() if 'sopro_sem_alcool' in f)
ORIG = sorted(f for f in D.session_file.unique() if f not in P_FILES)

def tipo(f):
    f = f.lower()
    if 'sopro_sem_alcool' in f: return 'Sopro sem álcool (27/11)'
    if 'alcool' in f or 'bebida' in f: return 'Bebida'
    if 'perfume' in f: return 'Perfume'
    if 'conversa' in f: return 'Conversa (sopro sem bebida)'
    if 'listerine' in f: return 'Enxaguante'
    return 'Ar parado e ambiente'

out = {}
# 1) um arquivo de fora, todos os 22 arquivos
pred = []
for f in sorted(D.session_file.unique()):
    m = fit(D[D.session_file != f]); t = D[D.session_file == f]
    pred.append(pd.DataFrame({'session_file': f, 'target': t.target.astype(str), 'pred': m.predict(t[COLS]).astype(str),
                              'prob': m.predict_proba(t[COLS])[:, list(m.classes_).index('sob_efeito')]}))
pred = pd.concat(pred)
o = pred[pred.session_file.isin(ORIG)]
out['lofo_19'] = compute_metrics(o.target, o.pred, LAB) | {'n_arquivos': len(ORIG)}
pa = pred.groupby('session_file').apply(lambda g: (g.target == g.pred).mean()).rename('acerto').reset_index()
pa['tipo'] = pa.session_file.map(tipo)
out['por_arquivo'] = pa.sort_values(['tipo', 'acerto']).to_dict('records')
out['por_tipo'] = pa.groupby('tipo').acerto.agg(['min', 'max', 'count']).reset_index().to_dict('records')
out['media_por_arquivo_19'] = float(pa[pa.session_file.isin(ORIG)].acerto.mean())
pp = pred[pred.session_file.isin(P_FILES)]
out['pessoas_novas'] = {'corretos': int((pp.pred == pp.target).sum()), 'n': len(pp), 'prob_min': float(pp.prob.min()), 'prob_max': float(pp.prob.max())}
mprod, _ = __import__('src.inference', fromlist=['load_model']).load_model(ML/'models/sob_efeito.joblib')
p3 = D[D.session_file.str.contains('p03')]
out['p03_modelo_servido'] = mprod.predict(p3[COLS]).tolist()

# 2) alertas simulados (janelas de 3 amostras a cada 3 s, alerta com 3 sob_efeito seguidas)
POS = sorted(f for f in D.session_file.unique() if f not in ANTES)   # placa atual (depois do ajuste)
def janelas(f, m):
    r = read_session_csv(P.raw_sessions_dir / f)
    t0, t1 = r.t_ms.min(), r.t_ms.max()
    ini = np.arange(t0 + 15000, t1 - 2000 - 30000 + 1, 3000)
    if len(ini) == 0: return 0, 0, 0
    att = pd.DataFrame({'attempt_id': [f'w{i}' for i in range(len(ini))], 'session_file': f, 'blow_start_s': ini/1000, 'blow_end_s': (ini+2000)/1000})
    ph, _ = assign_phases(r, att); fe, _ = compute_features(ph)
    fe = fe.set_index('attempt_id').reindex(att.attempt_id)
    ok = fe[COLS[0]].notna()
    pr = np.array(['sem_efeito'] * len(fe), dtype=object)
    if ok.any(): pr[ok.values] = m.predict(fe.loc[ok, COLS])
    seg = alertas = 0
    for p in pr:
        seg = seg + 1 if p == 'sob_efeito' else 0
        alertas += seg == 3
    return len(pr), int(alertas), round((t1 - t0)/60000, 1)

def sensibilidade(nome, excluir):
    lin = []
    for f in POS:
        treino = D[(D.session_file != f) & ~D.session_file.isin(excluir)]
        m = fit(treino); t = D[D.session_file == f]
        p = m.predict(t[COLS]).astype(str)
        n, al, mins = janelas(f, m)
        lin.append({'arquivo': f, 'classe': t.target.iloc[0], 'n': len(t), 'acertos': int((p == t.target.astype(str)).sum()),
                    'tp': int(((p == 'sob_efeito') & (t.target == 'sob_efeito')).sum()), 'fp': int(((p == 'sob_efeito') & (t.target != 'sob_efeito')).sum()),
                    'janelas': n, 'alertas': al, 'minutos': mins, 'y': t.target.astype(str).tolist(), 'p': p.tolist()})
    L = pd.DataFrame(lin)
    y = sum(L.y, []); p = sum(L.p, [])
    met = compute_metrics(pd.Series(y), pd.Series(p), LAB)
    beb = L[L.classe == 'sob_efeito']; sem = L[L.classe != 'sob_efeito']
    return {'opcao': nome, **{k: met[k] for k in ['recall_sob_efeito', 'precision_sob_efeito', 'balanced_accuracy']},
            'sessoes_bebida_com_alerta': f"{(beb.alertas > 0).sum()}/{len(beb)}", 'alertas_falsos': int(sem.alertas.sum()),
            'horas_sem_alcool': round(sem.minutos.sum()/60, 1), 'arquivos': len(L),
            'falsos_por_arquivo': sem[sem.alertas > 0][['arquivo', 'alertas']].to_dict('records')}
out['arquivos_placa_atual'] = POS
out['sensibilidade'] = [sensibilidade('Com 05/11 (produção)', set()), sensibilidade('Sem as bebidas de 05/11', BEB05), sensibilidade('Sem nada de 05/11', ANTES)]

# 3) balancear ou não, no teste reservado do modelo servido
def espalhar(df, n, seed=42):
    if len(df) <= n: return df
    idx = np.linspace(0, len(df) - 1, n).round().astype(int)
    return df.sort_values(['session_file', 'attempt_id']).iloc[idx]
sob_tr = tr[tr.target == 'sob_efeito']; trb = pd.concat([sob_tr, espalhar(tr[tr.target != 'sob_efeito'], len(sob_tr))])
sob_te = te[te.target == 'sob_efeito']; teb = pd.concat([sob_te, espalhar(te[te.target != 'sob_efeito'], len(sob_te))])
bal = []
for ntr, dtr in [('real', tr), ('balanceado por corte', trb)]:
    m = fit(dtr)
    for nte, dte in [('real', te), ('balanceado', teb)]:
        p = m.predict(dte[COLS]).astype(str); met = compute_metrics(dte.target.astype(str), pd.Series(p, index=dte.index), LAB)
        bal.append({'treino': f'{ntr} ({len(dtr)})', 'teste': f'{nte} ({len(dte)})', 'bal_acc': met['balanced_accuracy'], 'recall_sob': met['recall_sob_efeito'],
                    'acerto_sem': met['recall_sem_efeito'], 'alarmes_falsos': int(((p == 'sob_efeito') & (dte.target != 'sob_efeito')).sum())})
out['balanceamento'] = bal
out['n_treino_sem'] = int((tr.target != 'sob_efeito').sum())
json.dump(out, open(ML / 'reports' / 'producao_0312_recalculo.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False, default=float)
print(json.dumps({k: v for k, v in out.items() if k not in ('por_arquivo',)}, indent=1, ensure_ascii=False, default=float))
