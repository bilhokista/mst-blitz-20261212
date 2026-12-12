import os
import sys


def main():
    try:
        names = os.listdir("/input")
    except FileNotFoundError:
        names = []
    if names:
        name = names[0]
        f = open("/input/" + name, "rb")
        header = f.readline()
        data = f.read()
        f.close()
        file_mode = True
    else:
        name = ""
        raw = sys.stdin.buffer
        header = raw.readline()
        data = raw.read()
        file_mode = False

    hn = list(map(int, header.split()))
    if not hn:
        return
    n = hn[0]
    m = hn[1] if len(hn) > 1 else 0

    if n == 1:
        ans = 0
    elif m < n - 1:
        ans = -1
    else:
        a = list(map(int, data.split()))
        Us = a[0::3]
        Vs = a[1::3]
        Ws = a[2::3]

        if n <= 512 and m >= 64 * n:
            # Dense small-n graph: Prim with O(n^2) selection (C-accelerated
            # min/index over the dist list) avoids sorting all edges.
            # Parallel adjacency lists (neighbours / weights) beat lists of
            # tuples: no tuple allocation per directed edge.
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
            # Small-weight graphs (e.g. weights in {1,2,3}): counting-sort
            # buckets beat a full sort.  A 1024-edge sample gates the exact
            # max() check, so large-weight inputs pay only ~20us here.
            sample_max = max(Ws[:1024]) if Ws else 0
            bucket_ok = False
            wmax = 0
            if sample_max <= 4096:
                wmax = sample_max if m <= 1024 else max(Ws)
                bucket_ok = wmax <= 4096

            if bucket_ok:
                seen = bytearray(n)
                buckets = [[] for _ in range(wmax + 1)]
                for u, v, w in zip(Us, Vs, Ws):
                    seen[u] = 1
                    seen[v] = 1
                    buckets[w].append((u << 16) + v)
                if sum(seen) != n:
                    ans = -1
                else:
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
            else:
                # A vertex on no edge makes the answer -1; this C-speed
                # bytearray sweep is far cheaper than sort+Kruskal for
                # that case, and costs only a few ms otherwise.
                seen = bytearray(n)
                for u, v in zip(Us, Vs):
                    seen[u] = 1
                    seen[v] = 1
                if sum(seen) != n:
                    ans = -1
                else:
                    # Pack each edge into one int (w<2^62, u,v<2^16 because
                    # n<=50000): sorting single ints beats sorting tuples.
                    # w is decoded lazily, only for edges taken into the tree.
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
