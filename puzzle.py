import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import numpy as np
import random
import urllib.request
import io

class Puzzle:
    def __init__(self, root):
        self.root = root
        self.root.title("Puzzle")
        self.root.geometry("900x900")
        # sets the title to puzzle and the size of the screen to 900 by 900
        
        self.imageArray = None
        # holds the iamge as an array
        self.currentSquares = {} 
        # tracks the locations of the squares
        self.correctSquares = {} 
        # tracks the correct locations of the squares
        self.SquareLabels = {}
        self.selectedSquare = None
        # stores the first square the user clicked on
        self.moves = 0
        self.active = False
        # prevents the player from interacting with the puzzle
        
        self.startUI()

    def startUI(self):
        buttonFrame = tk.Frame(self.root)
        # containere for all the buttons
        buttonFrame.grid(row=0, column=0, padx=10, sticky="ew") 
        
        tk.Button(buttonFrame, text="Load Image", command=self.loadFile).pack(side=tk.LEFT, padx=2) 
        tk.Button(buttonFrame, text="Sample Image", command=self.loadSample).pack(side=tk.LEFT, padx=2) 
        tk.Button(buttonFrame, text="Random Image", command=self.loadRandom).pack(side=tk.LEFT, padx=2) 
        tk.Button(buttonFrame, text="Shuffle", command=self.shuffle).pack(side=tk.LEFT, padx=5) 
        tk.Button(buttonFrame, text="Reset", command=self.reset).pack(side=tk.LEFT, padx=2)

        tk.Label(buttonFrame, text="Rows:").pack(side=tk.LEFT)
        self.sbRow = tk.Spinbox(buttonFrame, from_=2, to=10, width=3)
        self.sbRow.pack(side=tk.LEFT, padx=2)
        
        tk.Label(buttonFrame, text="Cols:").pack(side=tk.LEFT)
        self.sbCol = tk.Spinbox(buttonFrame, from_=2, to=10, width=3) 
        self.sbCol.pack(side=tk.LEFT, padx=2)
        
        self.lblMoves = tk.Label(buttonFrame, text="Moves: 0")
        self.lblMoves.pack(side=tk.RIGHT, padx=20)
        
        self.puzzleBox = tk.Frame(self.root, width=850, height=850) 
        self.puzzleBox.grid(row=1, column=0) 
        self.puzzleBox.grid_propagate(False)

        self.squareContainer = None

    def loadFile(self):
        path = filedialog.askopenfilename(filetypes=[("Image Files", "*.jpg *.png")])
        if path:
            img = Image.open(path)
            self.processImage(img)
        else:
            return

    def loadSample(self):
        img = Image.open("sample_image.jpg")
        self.processImage(img)
        
    def loadRandom(self):
        req = urllib.request.urlopen("https://picsum.photos/1200/1200")
        data = req.read()
        img = Image.open(io.BytesIO(data))
        self.processImage(img)
    
    def processImage(self, img):
        img = img.convert("RGB")
        # prevents errors with the array by making sure it only has RGB colors
        img.thumbnail((800, 800), Image.Resampling.LANCZOS)
        # resizes the image to be 800 by 800
        
        background = Image.new("RGB", (800, 800), (40, 40, 40)) 
        x = (800 - img.width) // 2
        y = (800 - img.height) // 2
        # centers the background image
        background.paste(img, (x, y))
        
        self.imageArray = np.array(background)
        self.createPuzzle()

    def slicedImage(self, row, col, rows, cols):
        h, w, _ = self.imageArray.shape
        # finds the height and width of the array
        squareHeight = h // rows
        squareWidth = w // cols
        # gets how tall and wide each square should be
        
        startHeight = row * squareHeight
        endHeight = startHeight + squareHeight
        # gets the coordinates for where the square should start and end (height wise)
        startWidth = col * squareWidth
        endWidth = startWidth + squareWidth
        # gets the coordinates for where the square should start and end (width wise)
        
        return self.imageArray[startHeight:endHeight, startWidth:endWidth]
        # returns the pixels in between the start and end for height and width
    
    def createPuzzle(self):
        row = int(self.sbRow.get())
        col = int(self.sbCol.get())

        self.currentSquares.clear()
        self.correctSquares.clear()
        # clears the current and correct arrays from any pervious images

        for r in range(row):
            for c in range(col):
                slicedArr = self.slicedImage(r, c, row, col)
                self.currentSquares[(r, c)] = slicedArr
                self.correctSquares[(r, c)] = slicedArr
                # loops through the entire image and saves the sliced image into the current and correct arrays
        self.drawBoard()

    def drawBoard(self):
        if self.squareContainer:
            # if a container already exists, destroys all the widgets and then the container itself to prevent overlap
            for widget in self.squareContainer.winfo_children():
                widget.destroy()
            self.squareContainer.destroy()
            
        self.squareContainer = tk.Frame(self.puzzleBox)
        self.squareContainer.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        row = int(self.sbRow.get())
        col = int(self.sbCol.get())
        default = self.squareContainer.cget("bg")

        for r in range(row):
            for c in range(col):
                squares = self.currentSquares[(r, c)]
                img = Image.fromarray(squares)
                # converts the array into an image
                photo = ImageTk.PhotoImage(img)
                # converts the image into a TK object

                label = tk.Label(self.squareContainer, image=photo, highlightthickness=3, highlightbackground=default, highlightcolor=default)
                # creates the container for the image 
                label.tile_key = (r, c) 
                label.image = photo 
                label.bind("<Button-1>", self.click) 
                label.grid(row=r, column=c)
    
    def click(self, event):
        if not self.active: 
            return
            # if active is false, the player cannot click on the puzzle
        clicked = event.widget
        # finds the square the user clicked on
        clickedKey = clicked.tile_key
        default = self.squareContainer.cget("bg")

        if self.selectedSquare is None:
            # if theres no square thats already saved in selected square
            self.selectedSquare = clickedKey
            # gets the square the user clicked
            clicked.config(highlightbackground="red", highlightcolor="red")
            # turns the square highlighted red 
        elif self.selectedSquare == clickedKey:
            clicked.config(highlightbackground=default, highlightcolor=default)
            # if the square is the same as the one already selected, changes the highlight back to what it was before
            self.selectedSquare = None
            # does not save the selected square
        else:
            k1 = self.selectedSquare
            k2 = clickedKey
            self.currentSquares[k1], self.currentSquares[k2] = self.currentSquares[k2], self.currentSquares[k1] 
            # swaps the selected square with the square that was clicked
            
            self.selectedSquare = None
            # resets the selected square for the next move
            self.moves += 1 
            # adds one to move count
            self.lblMoves.config(text=f"Moves: {self.moves}")
            self.drawBoard() 
            # redraws the board
            self.root.after(100, self.win)
            # waits a second, and then checks if the user won (was causing crashes without this)

    def shuffle(self):
        if self.imageArray is None: 
            return
        keys = list(self.currentSquares.keys()) 
        # gets the static grid positions of the board
        values = list(self.currentSquares.values()) 
        # gets the image pieces on the board
        random.shuffle(values) 
        # randomly shuffles the image pieces
        
        for key, value in zip(keys, values): 
            self.currentSquares[key] = value 
            # sets the shuffled image pieces to the static positions on the board
            
        self.active = True
        # allows the player to start the puzzle
        self.selectedSquare = None
        # resets the selected square
        self.sbRow.config(state="disabled")
        self.sbCol.config(state="disabled")
        # disables the buttons to change the rows and columns
        self.drawBoard()
        # redraws the board

    def reset(self):
        if self.imageArray is None: 
            return
        
        for k in self.correctSquares:
            self.currentSquares[k] = self.correctSquares[k]
            # sets the current image to be equal to the correct image
            
        self.moves = 0
        self.lblMoves.config(text=f"Moves: {self.moves}")
        # resets the move counter
        
        self.active = False
        # prevents the player from interacting with the puzzle
        self.selectedSquare = None
        # resets the selected square
        self.sbRow.config(state="normal")
        self.sbCol.config(state="normal")
        # enables the buttons if they're disabled
        
        self.drawBoard()
        # redraws the board

    def win(self):
        for k in self.currentSquares:
            if not np.array_equal(self.currentSquares[k], self.correctSquares[k]): 
                return
            # if the current squares is not equal to the correct squares then do nothing
                
        self.active = False
        # prevents the player from interacting with the puzzle
        messagebox.showinfo("Congratulations", "You solved the puzzle! :)")
        # triggers a pop up window saying the user won



root = tk.Tk()
app = Puzzle(root)
root.mainloop()