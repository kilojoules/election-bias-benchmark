"""Detached backstop for runpod_sweep.py: terminate our pods that outlive their roster hours (2026-11-22).

RunPod did not honour terminateAfter on 2026-11-21, and the launcher died with the Claude session, so two finished pods
idled ~20 h. Run this with nohup, separately from the launchers: every 5 min it lists the account's pods and terminates any
julian-election-sweep-<pod> named on the command line whose uptime exceeds that pod's roster "hours" + GRACE_H (the
launcher's own deadline is hours - 0.4, so the launcher normally pulls results first). It exits once every named pod has
been seen and is gone, or after 36 h. Only pods passing runpod_sweep.assert_mine are touched.
Usage: nohup python3 scripts/pod_watchdog.py fl4 fl5 fl6 > logs/watchdog.out 2>&1 &"""
import sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import runpod_sweep as R

GRACE_H = 0.75


def main():
    names = {f"{R.POD_PREFIX}{p}": R.ROSTER["pods"][p]["hours"] for p in sys.argv[1:]}
    seen, t0 = set(), time.time()
    R.log(f"watchdog for {sorted(names)} (grace {GRACE_H} h)")
    while time.time() - t0 < 36 * 3600:
        try:
            live = {p["name"]: p["id"] for p in R.my_pods() if p.get("name") in names}
            seen |= set(live)
            for name, pid in live.items():
                d = R.gql('query{ pod(input:{podId:"%s"}){ runtime{ uptimeInSeconds } } }' % pid)
                up = float((((d.get("data") or {}).get("pod") or {}).get("runtime") or {}).get("uptimeInSeconds") or 0)
                if up > 3600 * (names[name] + GRACE_H):
                    R.log(f"{name} ({pid}) up {up/3600:.1f} h > {names[name]} + {GRACE_H} h: terminating")
                    R.terminate(pid)
            if seen and seen == set(names) and not live:
                R.log("all watched pods gone; exiting")
                return
        except Exception as e:
            R.log(f"watchdog poll failed: {str(e)[:200]}")
        time.sleep(300)
    R.log("watchdog lifetime reached")


if __name__ == "__main__":
    main()
