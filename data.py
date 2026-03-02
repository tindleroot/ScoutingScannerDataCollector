from dataclasses import dataclass
from typing import List


@dataclass
class ScoutingSample:
    author: str
    matchNum: int
    robot: str
    teamNum: str
    data: list

def scoutingSampleFromList(dataList: List[str]) -> ScoutingSample:
    scouterName = dataList[0]
    matchNum = dataList[3]
    robot = dataList[4]
    teamNum = dataList[5]
    return ScoutingSample(scouterName, matchNum, robot, teamNum, dataList)