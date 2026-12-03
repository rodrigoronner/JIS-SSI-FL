"""Quatro configuracoes, divisao por paciente (90/10), teste intocado.
Uso: python rodar_r2.py <src_do_repo> <dados.csv> <pasta_saida> <rodadas> <sementes...>
Requer no Hardhat local com FLRegistry implantado."""
import sys, time
src, data, out, rounds = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
seeds = [int(s) for s in sys.argv[5:]]
sys.path.insert(0, src)
from blockchain_manager import BlockchainManager
from data_loader import load_and_process_mimic
from main_tbfl_simulation import run_simulation, ARGS, CONTRACT_ADDRESS
bc = BlockchainManager(CONTRACT_ADDRESS)
honest = [bc.get_account(i) for i in range(1, 11)]
sybils = [bc.get_account(i) for i in range(11, 16)]
for w in honest:
    bc.issue_credential(w)
for seed in seeds:
    args = dict(ARGS, rounds=rounds, seed=seed)
    print("=== semente", seed, "config", args, flush=True)
    Xtr, ytr, Xte, yte, clients = load_and_process_mimic(data, 10, dirichlet_alpha=args['dirichlet_alpha'], seed=seed)
    print("teste: n=%d obitos=%d" % (len(yte), int(yte.sum())), flush=True)
    for mode in ('proposed', 'baseline', 'reputation', 'pki'):
        t = time.time()
        df = run_simulation(mode, mode, bc, honest, sybils, clients, Xte, yte, Xtr.shape[1], args)
        df.to_csv(f"{out}/s{seed}_{mode}.csv", index=False)
        r = df.iloc[-1]
        print("FINAL s%d %s AUC=%.4f P=%.4f R=%.4f F1=%.4f (%.0fs)" % (seed, mode, r.auc, r.precision, r.recall, r.f1, time.time() - t), flush=True)
print("FIM", flush=True)
