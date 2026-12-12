import os
import sys


def main():
    try:
        names = os.listdir("/input")
    except FileNotFoundError:
        names = []
    if names:
        name = names[0]
        data = open("/input/" + name, "rb").read()
        file_mode = True
    else:
        name = ""
        data = sys.stdin.buffer.read()
        file_mode = False

    a = list(map(int, data.split()))
    if not a:
        return
    n = a[0]
    m = a[1]

    if n == 1:
        ans = 0
    elif m < n - 1:
        ans = -1
    elif n <= 512 and m >= 64 * n:
        Us = a[2::3]
        Vs = a[3::3]
        Ws = a[4::3]
        av = [[] for _ in range(n)]
        aw = [[] for _ in range(n)]
        for u, v, w in zip(Us, Vs, Ws):
            if u != v:
                av[u].append(v)
                aw[u].append(w)
                av[v].append(u)
                aw[v].append(w)
        INF = 1 << 62
        dist = [INF] * n
        dist[0] = 0
        used = bytearray(n)
        total = 0
        connected = True
        for _ in range(n):
            best = min(dist)
            if best == INF:
                connected = False
                break
            u = dist.index(best)
            used[u] = 1
            total += best
            dist[u] = INF
            for v, w in zip(av[u], aw[u]):
                if not used[v] and w < dist[v]:
                    dist[v] = w
        ans = total if connected else -1
    else:
        Ws = None
        wmax = 0
        if max(a[4:3076:3]) <= 4096:
            Ws = a[4::3]
            wmax = max(Ws)
        if Ws is not None and wmax <= 4096:
            Us = a[2::3]
            Vs = a[3::3]
            buckets = [[] for _ in range(wmax + 1)]
            for u, v, w in zip(Us, Vs, Ws):
                buckets[w].append((u << 16) + v)
            parent = list(range(n))
            rk = [0] * n
            par = parent
            total = 0
            taken = 0
            need = n - 1
            done = False
            for bw, b in enumerate(buckets):
                for p in b:
                    u = p >> 16
                    v = p & 65535
                    ru = u
                    while par[ru] != ru:
                        par[ru] = par[par[ru]]
                        ru = par[ru]
                    rv = v
                    while par[rv] != rv:
                        par[rv] = par[par[rv]]
                        rv = par[rv]
                    if ru == rv:
                        continue
                    if rk[ru] < rk[rv]:
                        ru, rv = rv, ru
                    par[rv] = ru
                    if rk[ru] == rk[rv]:
                        rk[ru] += 1
                    total += bw
                    taken += 1
                    if taken == need:
                        done = True
                        break
                if done:
                    break
            ans = total if taken == need else -1
        elif 2 * m >= 5 * n:
            Us = a[2::3]
            Vs = a[3::3]
            if Ws is None:
                Ws = a[4::3]
            seen = bytearray(n)
            for u, v in zip(Us, Vs):
                seen[u] = 1
                seen[v] = 1
            if sum(seen) != n:
                ans = -1
            else:
                e = [((w << 32) + (u << 16) + v) for u, v, w in zip(Us, Vs, Ws)]
                e.sort()
                parent = list(range(n))
                rk = [0] * n
                par = parent
                total = 0
                taken = 0
                need = n - 1
                for p in e:
                    u = (p >> 16) & 65535
                    v = p & 65535
                    ru = u
                    while par[ru] != ru:
                        par[ru] = par[par[ru]]
                        ru = par[ru]
                    rv = v
                    while par[rv] != rv:
                        par[rv] = par[par[rv]]
                        rv = par[rv]
                    if ru == rv:
                        continue
                    if rk[ru] < rk[rv]:
                        ru, rv = rv, ru
                    par[rv] = ru
                    if rk[ru] == rk[rv]:
                        rk[ru] += 1
                    total += p >> 32
                    taken += 1
                    if taken == need:
                        break
                ans = total if taken == need else -1
        else:
            e = [((a[i + 2] << 32) + (a[i] << 16) + a[i + 1]) for i in range(2, len(a) - 2, 3)]
            e.sort()
            parent = list(range(n))
            rk = [0] * n
            par = parent
            total = 0
            taken = 0
            need = n - 1
            for p in e:
                u = (p >> 16) & 65535
                v = p & 65535
                ru = u
                while par[ru] != ru:
                    par[ru] = par[par[ru]]
                    ru = par[ru]
                rv = v
                while par[rv] != rv:
                    par[rv] = par[par[rv]]
                    rv = par[rv]
                if ru == rv:
                    continue
                if rk[ru] < rk[rv]:
                    ru, rv = rv, ru
                par[rv] = ru
                if rk[ru] == rk[rv]:
                    rk[ru] += 1
                total += p >> 32
                taken += 1
                if taken == need:
                    break
            ans = total if taken == need else -1

    out = b"%d\n" % ans
    if file_mode:
        base = name[:-3] if name.endswith(".in") else name
        outpath = "/output/" + base + ".out"
        try:
            with open(outpath, "wb") as o:
                o.write(out)
        except FileNotFoundError:
            os.makedirs("/output", exist_ok=True)
            with open(outpath, "wb") as o:
                o.write(out)
    else:
        sys.stdout.buffer.write(out)


if __name__ == "__main__":
    main()
