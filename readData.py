import data
from typing import Dict, List

SCANNER_PREFIX = '~' # Character that the scanner uses as prefix for input stream
RETURN_CODE = 13 # ASCII key code for RETURN (Enter), marks the end of QR input from the scanner

class QRScannerReader:
    # dict key is (str): <matchNum>-<robot>-<scouterInitials> e.g. 4-b2-abc
    dataset: Dict[str, data.ScoutingSample]
    line: str = ''
    isReadingLine: bool = False
    validatedLineLength: int = -1

    def __init__(self, dataset: Dict[str, data.ScoutingSample]=None):
        self.dataset = {} if dataset is None else dataset
        

    # Netum QR scanner acts as a keyboard, creating a series of simulated key presses
    # after scanning which need to be handled 1 by 1.
    # Returns true if a line ends on this event, false otherwise
    def inputKeyStroke(self, event) -> data.ScoutingSample:
        if self.isReadingLine:
            # In line reading mode, ingest the next character until CR indicates end of input
            # print(event.char, event.keysym, event.keycode)
            if (event.keycode == RETURN_CODE):
                # End of input line, handle complete data line and reset
                return self.processEndOfLine()
            else:
                # Standard input, append character to saved line
                self.line += event.char
        else:
            # Not in line reading mode, check for prefix input to start line, otherwise reject input
            if event.char == SCANNER_PREFIX:
                self.isReadingLine = True
        return None

    def processEndOfLine(self) -> data.ScoutingSample:
        result: data.ScoutingSample = None
        # Split input on tab (delimeter from QR input)
        splitInput = self.line.split('\t')

        if self.validatedLineLength < 0:
            # Assign validated line length to first processed line
            self.validatedLineLength = len(splitInput)
            result = self.addItemToDataset(splitInput)
        else:
            # Only accept data that has same length as validated line length
            if len(splitInput) == self.validatedLineLength:
                print(f'Line has valid input length [{len(splitInput)}]: {splitInput}')
                result = self.addItemToDataset(splitInput)
            else:
                print(f'Input invalid due to wrong line length [{len(splitInput)}]: {splitInput}')

        self.line = ''
        self.isReadingLine = False
        return result
        

    def addItemToDataset(self, input: List[str]) -> data.ScoutingSample:
        scouterName = input[0]
        matchNum = input[3]
        robot = input[4]
        teamNum = input[5]
        key = f'{matchNum}-{robot}-{scouterName}'
        self.dataset[key] = data.ScoutingSample(scouterName, matchNum, robot, teamNum, input)
        return self.dataset[key]

    def getAllData(self):
        return self.dataset

    def getScoutingDataForMatch(self, matchNum: int) -> List[data.ScoutingSample]:
        return [sample for key, sample in self.dataset.items() if key.startswith(f'{matchNum}-')]