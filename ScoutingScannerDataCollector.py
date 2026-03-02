import tkinter
from tkinter import ttk
from readData import QRScannerReader
from csvHandler import ScoutingCsvHandler
from typing import Dict, List
from data import ScoutingSample
from PIL import Image, ImageTk

CSV_FILENAME = r'./data.csv'

class App:
    gui: tkinter.Tk
    frame: ttk.Frame

    matchNumberLabel: ttk.Label
    robotLabels: Dict[str, ttk.Label]

    matchNumberVar: tkinter.StringVar
    robotStringVars: Dict[str, tkinter.StringVar]

    thisHasFocus: bool = False
    dataReader: QRScannerReader
    csvHandler: ScoutingCsvHandler
    currentMatchView: int = 1

    def __init__(self):
        # Setup IO handlers
        self.csvHandler = ScoutingCsvHandler()
        self.dataReader = QRScannerReader(self.csvHandler.readCsvIfExists(CSV_FILENAME))

        # Setup GUI
        self.gui = tkinter.Tk(screenName='Scouting QR Data Collector')
        self.frame = ttk.Frame(self.gui, padding=10)
        self.frame.grid()
        self.frame.rowconfigure(1, minsize=200)
        self.frame.rowconfigure(2, minsize=200)
        self.frame.columnconfigure(0, minsize=200)
        self.frame.columnconfigure(1, minsize=200)
        self.frame.columnconfigure(2, minsize=200)

        # Setup Label text
        self.matchNumberVar = tkinter.StringVar(self.gui, f'Match {self.currentMatchView}')
        self.robotStringVars = {
            'r1': tkinter.StringVar(self.gui, ''),
            'r2': tkinter.StringVar(self.gui, ''),
            'r3': tkinter.StringVar(self.gui, ''),
            'b1': tkinter.StringVar(self.gui, ''),
            'b2': tkinter.StringVar(self.gui, ''),
            'b3': tkinter.StringVar(self.gui, '')
        }

        # Setup label objects
        robotFont = ('TkDefaultFont', 20)
        self.matchNumberLabel = tkinter.Label(self.frame, textvariable=self.matchNumberVar, font=('TkDefaultFont', 40)).grid(column=0, row=0)
        self.robotLabels = {
            'r1': tkinter.Label(self.frame, textvariable=self.robotStringVars['r1'], width=15, height=6, font=robotFont),
            'r2': tkinter.Label(self.frame, textvariable=self.robotStringVars['r2'], width=15, height=6, font=robotFont),
            'r3': tkinter.Label(self.frame, textvariable=self.robotStringVars['r3'], width=15, height=6, font=robotFont),
            'b1': tkinter.Label(self.frame, textvariable=self.robotStringVars['b1'], width=15, height=6, font=robotFont),
            'b2': tkinter.Label(self.frame, textvariable=self.robotStringVars['b2'], width=15, height=6, font=robotFont),
            'b3': tkinter.Label(self.frame, textvariable=self.robotStringVars['b3'], width=15, height=6, font=robotFont)
        }

        for index, robot in enumerate(['r1', 'r2', 'r3', 'b1', 'b2', 'b3']):
            self.robotLabels[robot].grid(column=index % 3, row=int(1+index/3), ipadx=5, ipady=5)

        # Setup buttons
        leftArrow = ImageTk.PhotoImage(Image.open('bin/leftarrow.png').resize((100, 100)).crop([0, 20, 100, 80]))
        rightArrow = ImageTk.PhotoImage(Image.open('bin/rightarrow.png').resize((100, 100)).crop([0, 20, 100, 80]))
        tkinter.Button(self.frame, image=leftArrow, command=self.handleMatchDownButton).grid(column=1, row=0)
        tkinter.Button(self.frame, image=rightArrow, command=self.handleMatchUpButton).grid(column=2, row=0)

        # Setup bindings and remaining UI settings

        self.gui.bind('<Key>', self.handleKeyboardInput)
        self.gui.bind('<FocusIn>', self.handleFocusIn)
        self.gui.bind('<FocusOut>', self.handleFocusOut)
        self.gui.title('Scouting QR Data Collector')
        self.gui.geometry('785x500')
        self.update(newData=False)
        self.gui.mainloop()

    def handleKeyboardInput(self, event):
        if self.thisHasFocus:
            # If inputKeyStroke returns true (line is handled)
            sample: ScoutingSample = self.dataReader.inputKeyStroke(event)
            if sample is not None:
                self.currentMatchView = int(sample.matchNum)
                self.gui.after(1, self.update)

    # Handle tkinter event where the app window is put in focus (clicked/tabbed into)
    def handleFocusIn(self, event):
        self.thisHasFocus = True

    # Handle tkinter event where the app window is put out of focus (clicked/tabbed away)
    def handleFocusOut(self, event):
        self.thisHasFocus = False

    # Move the match view down by 1
    def handleMatchDownButton(self):
        self.currentMatchView = max(self.currentMatchView - 1, 1)
        self.matchNumberVar.set(f'Match {self.currentMatchView}')
        self.update(newData=False)

    # Move the match view up by 1
    def handleMatchUpButton(self):
        self.currentMatchView += 1
        self.matchNumberVar.set(f'Match {self.currentMatchView}')
        self.update(newData=False)

    # After a complete scouting sample is collected, update the UI
    def update(self, newData: bool = True):
        self.matchNumberVar.set(f'Match {self.currentMatchView}')
        matchSamples: List[ScoutingSample] = self.dataReader.getScoutingDataForMatch(self.currentMatchView)
        robotsWithSampleCount = 0
        for robot in ['r1', 'r2', 'r3', 'b1', 'b2', 'b3']:
            samples: List[ScoutingSample] = [s for s in matchSamples if s.robot == robot]
            if len(samples) == 0:
                # Red rectangle
                self.robotLabels[robot].config(background='red' if robot.startswith('r') else 'blue')
                self.robotStringVars[robot].set('')
            else:
                robotsWithSampleCount += 1
                # Green rectangle
                self.robotLabels[robot].config(background='lightgreen')
                self.robotStringVars[robot].set(f'{samples[0].teamNum}\n' + '\n'.join([s.author for s in samples]))
        
        if newData:
            # Write all data to CSV
            self.csvHandler.writeCsv(CSV_FILENAME, self.dataReader.getAllData())

            # Automatically increment match if all 6 robots are scouted
            if robotsWithSampleCount == 6:
                self.currentMatchView += 1
                self.update()
            

App()
