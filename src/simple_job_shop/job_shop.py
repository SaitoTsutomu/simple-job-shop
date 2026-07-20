from collections import defaultdict
from dataclasses import dataclass
from itertools import pairwise

import numpy as np
from ortools.sat.python import cp_model


@dataclass
class Result:
    """結果"""

    makespan: int
    start_list: list[list[int]]


@dataclass
class Process:
    """処理"""

    id: int  # 機械の番号
    time: int  # 機械の処理時間
    start: cp_model.IntVar  # 開始時刻
    interval: cp_model.IntervalVar  # 処理区間

    @property
    def end(self) -> cp_model.LinearExpr:
        """終了時刻"""
        return self.start + self.time


def solve_flow_shop(time_list: list[list[int]]) -> Result | None:
    """フローショップ問題を解く

    :param time_list: ジョブごと機械ごとの処理時間
    :return: メイクスパンとジョブごと機械ごとの開始時刻
    """
    times = np.array(time_list)
    n_times, n_machines = times.shape
    m = cp_model.CpModel()
    horizon = int(times.sum())
    # 各ジョブ各機械の開始
    v = np.array([[m.new_int_var(0, horizon, f"v_{i}_{j}") for j in range(n_machines)] for i in range(n_times)])
    for i in range(n_times):
        for j in range(n_machines - 1):
            m.add(v[i, j + 1] >= v[i, j] + times[i, j])
    for j in range(n_machines):
        m.add_no_overlap(m.new_fixed_size_interval_var(v[i, j], times[i, j], f"vi_{i}_{j}") for i in range(n_times))
    makespan = m.new_int_var(0, horizon, "makespan")
    m.add_max_equality(makespan, (v + times).ravel())
    m.minimize(makespan)

    solver = cp_model.CpSolver()
    status = solver.solve(m)
    if status not in {cp_model.OPTIMAL, cp_model.FEASIBLE}:
        return None
    vv = np.array(solver.values(v.ravel())).reshape(n_times, -1).tolist()
    return Result(solver.value(makespan), vv)


def get_data(
    m: cp_model.CpModel,
    id_list: list[list[int]],
    time_list: list[list[int]],
) -> tuple[int, list[list[Process]]]:
    """ジョブごと処理リスト"""
    data: list[list[Process]] = []
    horizon = int(np.concatenate(time_list).sum())
    for i, (ids, times) in enumerate(zip(id_list, time_list, strict=True)):
        lst: list[Process] = []
        for j, (id_, time) in enumerate(zip(ids, times, strict=True)):
            start = m.new_int_var(0, horizon, f"vs_{i}_{j}")
            interval = m.new_fixed_size_interval_var(start, time, f"vi_{i}_{j}")
            lst.append(Process(id=id_, time=time, start=start, interval=interval))
        data.append(lst)
    return horizon, data


def solve_job_shop(id_list: list[list[int]], time_list: list[list[int]]) -> Result | None:
    """フローショップ問題を解く

    :param id_list: ジョブごと処理順ごとの機械の番号
    :param time_list: ジョブごと処理順ごとの機械の処理時間
    :return: メイクスパンとジョブごと処理順ごとの開始時刻
    """
    m = cp_model.CpModel()
    horizon, data = get_data(m, id_list, time_list)
    dc_proc = defaultdict(list)  # 機械ごとの処理リスト
    for procs in data:
        for proc in procs:
            dc_proc[proc.id].append(proc)
        for proc1, proc2 in pairwise(procs):
            m.add(proc2.start >= proc1.end)  # 同じジョブ内の順序制約
    for procs in dc_proc.values():
        # 同じ機械でのオーバーラップ禁止制約
        m.add_no_overlap(proc.interval for proc in procs)
    makespan = m.new_int_var(0, horizon, "makespan")
    m.add_max_equality(makespan, [proc.end for procs in data for proc in procs])
    m.minimize(makespan)

    solver = cp_model.CpSolver()
    status = solver.solve(m)
    if status not in {cp_model.OPTIMAL, cp_model.FEASIBLE}:
        return None
    return Result(
        solver.value(makespan),
        [[solver.value(proc.start) for proc in procs] for procs in data],
    )
