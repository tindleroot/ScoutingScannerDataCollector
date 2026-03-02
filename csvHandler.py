from typing import Dict
from csv import reader, writer
import data
from pathlib import Path

class ScoutingCsvHandler:

    def readCsvIfExists(self, filename: str) -> Dict[str, data.ScoutingSample]:
        filePath = Path(filename)
        if filePath.exists():
            with open(filePath, 'r') as csvFile:
                csvReader = reader(csvFile, delimiter='\t')
                result = {}
                for row in list(csvReader):
                    sample = data.scoutingSampleFromList(row)
                    result[f'{sample.matchNum}-{sample.robot}-{sample.author}'] = sample
                return result
        return {}
        

    def writeCsv(self, filename: str, data: Dict[str, data.ScoutingSample]):
        keys = list(data.keys())
        keys.sort(key=self.__sortSamples__)
        csvData = [data[sample].data for sample in keys]
        with open(filename, 'w', newline='') as csvFile:
            csvWriter = writer(csvFile, delimiter='\t')
            csvWriter.writerows(csvData)

    def __sortSamples__(self, item: str):
        return int(item.split(sep='-')[0])