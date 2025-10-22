from collections import deque

def findStartAndTarget(maze):
    start = target = None
    for r, row in enumerate(maze):
        for c, ch in enumerate(row):
            if ch == 'S':
                start = (r, c)
            elif ch == 'T':
                target = (r, c)
    return start, target

def bridgeOrientationAtTime(tMod):
    return 'vertical' if tMod < 2 else 'horizontal'

def canMoveAcrossBridge(fromCh, toCh, dr, dc, arrivalTimeMod):
    axis = 'vertical' if dr != 0 else 'horizontal'
    
    if toCh == 'B':
        if bridgeOrientationAtTime(arrivalTimeMod) != axis:
            return False
        
    if fromCh == 'B':
        if bridgeOrientationAtTime(arrivalTimeMod) != axis:
            return False
    return True

def bfsShortestPath(maze):
    rows, cols = len(maze), len(maze[0])
    start, target = findStartAndTarget(maze)
    if not start or not target:
        return None, -1

    dirs = [(-1, 0), (0, 1), (1, 0), (0, -1)]
    visited = set()
    parent = dict() 
    q = deque()

    startState = (start[0], start[1], 0)
    q.append(startState)
    visited.add(startState)
    parent[startState] = None

    while q:
        r, c, tMod = q.popleft()
        currentTime = tMod  
        if (r, c) == target:
            pathStates = []
            cur = (r, c, tMod)
            while cur is not None:
                pathStates.append((cur[0], cur[1]))
                cur = parent[cur]
            pathStates.reverse()
            steps = len(pathStates) - 1
            return pathStates, steps

        for dr, dc in dirs:
            nr, nc = r + dr, c + dc
            if not (0 <= nr < rows and 0 <= nc < cols):
                continue
            if maze[nr][nc] == '#':
                continue
            arrivalTimeMod = (tMod + 1) % 4
            if not canMoveAcrossBridge(maze[r][c], maze[nr][nc], dr, dc, arrivalTimeMod):
                continue
            nextState = (nr, nc, arrivalTimeMod)
            if nextState in visited:
                continue
            visited.add(nextState)
            parent[nextState] = (r, c, tMod)
            q.append(nextState)

        waitArrivalMod = (tMod + 1) % 4
        waitState = (r, c, waitArrivalMod)
        if waitState not in visited:
            visited.add(waitState)
            parent[waitState] = (r, c, tMod)
            q.append(waitState)
        return None, -1
    return None, -1

if __name__ == '__main__':
    maze = [
        "S.#..",
        ".B.B.",
        "..#..",
        "...B.",
        "....T"
    ]

    path, steps = bfsShortestPath(maze)
    if path is None:
        print("No path found")
    else:
        print("Path:", path)
        print("Steps:", steps)