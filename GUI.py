#!/usr/bin/env python3
# -*- coding: utf-8 -*-


# import all the required  modules
import threading
import select
from tkinter import *
from tkinter import font
from tkinter import filedialog as fd
from tkinter.ttk import *
from chat_utils import *
import json
import base64

# GUI class for the chat
class GUI:
    # constructor method
    def __init__(self, send, recv, sm, s):
        # chat window which is currently hidden
        self.Window = Tk()
        style = Style()
        print(style.theme_names)
        style.theme_use('vista')
        self.state = 1
        self.Window.withdraw()
        self.send = send
        self.recv = recv
        self.sm = sm
        self.socket = s
        self.my_msg = ""
        self.system_msg = ""

    def login(self):
        # login window
        self.login = Toplevel()
        # set the title
        self.login.title("Login")
        self.login.resizable(width = False, 
                             height = False)
        self.login.configure(width = 400,
                             height = 300)
        # create a Label
        self.pls = Label(self.login, 
                       text = "Please login to continue",
                       justify = CENTER)
          
        self.pls.place(relheight = 0.15,
                       relx = 0.2, 
                       rely = 0.07)
        # create a Label
        self.labelName = Label(self.login,
                               text = "Name: ")
          
        self.labelName.place(relheight = 0.2,
                             relx = 0.1, 
                             rely = 0.2)
          
        # create a entry box for 
        # tyoing the message
        self.entryName = Entry(self.login)
        self.entryName.place(relwidth = 0.4, 
                             relheight = 0.12,
                             relx = 0.35,
                             rely = 0.2)
        self.entryName.bind('<Return>', self.goAhead(self.entryName.get()))
        # set the focus of the curser
        self.entryName.focus()
          
        # create a Continue Button 
        # along with action
        self.go = Button(self.login,
                         text = "CONTINUE", 
                         command = lambda: self.goAhead(self.entryName.get()))
          
        self.go.place(relx = 0.4,
                      rely = 0.55)
        self.Window.mainloop()
  
    def goAhead(self, name):
        if len(name) > 0:
            msg = json.dumps({"action":"login", "name": name})
            self.send(msg)
            response = json.loads(self.recv())
            if response["status"] == 'ok':
                self.login.destroy()
                self.sm.set_state(S_LOGGEDIN)
                self.sm.set_myname(name)
                self.layout(name)
                self.textCons.config(state = NORMAL)  
                self.textCons.insert(END, menu +"\n\n")      
                self.textCons.config(state = DISABLED)
                self.textCons.see(END)
        # the thread to receive messages
            process = threading.Thread(target=self.proc)
            process.daemon = True
            process.start()
  
    # The main layout of the chat
    def layout(self,name):

        self.name = name

        # to show chat window
        self.Window.deiconify()
        self.Window.title("CHATROOM")
        self.Window.resizable(width=True, height=True)

        self.Window.columnconfigure(0, weight=2)
        self.Window.columnconfigure(1, weight=1)
        self.Window.rowconfigure(0, weight=1)
        self.Window.rowconfigure(1, weight=9)
        self.Window.rowconfigure(2, weight=3)
        
        # the label which displays username
        self.labelHead = Label(self.Window,
                              text = self.name)
        self.labelHead.grid(row=0, column=0, padx=10, pady=5, sticky="nsew")

        # the responding chat box
        self.textCons = Text(self.Window)
        self.textCons.grid(row=1, column=0, padx=10, pady=5, sticky='nsew')

        # the background of the entry box and the send button
        self.labelBottom = Label(self.Window, background="#FFE211")
        self.labelBottom.grid(row=2, column=0, padx=10, pady=5, sticky='nsew')
        self.labelBottom.columnconfigure(0, weight=8)
        self.labelBottom.columnconfigure(1, weight=2)

        # entry box
        self.entryMsg = Entry(self.labelBottom)
        self.entryMsg.grid(row=0, column=0, padx=10, pady=5, sticky='nsew')
        self.entryMsg.bind("<Enter>", self.sendButton(self.entryMsg.get()))
        self.entryMsg.focus()
          
        # send button
        self.buttonMsg = Button(self.labelBottom,
                                text = "Send",
                                command = lambda : self.sendButton(self.entryMsg.get()))
        self.buttonMsg.grid(row=0, column=1, padx=10, pady=5, sticky='nsew')
        self.textCons.config(cursor = "arrow")
          
        # scroll bar
        scrollbar = Scrollbar(self.textCons)
        scrollbar.config(command = self.textCons.yview)

        # tool bar label
        self.labelToolbar = Label(self.Window)
        self.labelToolbar.grid(row=1, column=1, padx=0, pady=5, sticky="nsew")

        # quit button
        self.buttonQuit = Button(self.labelToolbar,
                                 text = "Quit Chat System",
                                 command= lambda : self.requestInfo('q'))
        self.buttonQuit.grid(row=1, column=0, padx=10, pady=5)

        # connect button
        self.buttonConnect = Button(self.labelToolbar,
                                 text = "Connect to",
                                 command = lambda : self.requestInfo('c ', self.entryConnect.get()))
        self.buttonConnect.grid(row=2, column=0, padx=10, pady=5)

        # connect entry
        self.entryConnect = Entry(self.labelToolbar)
        self.entryConnect.grid(row=2, column=1, padx=10, pady=5)

        # who button
        self.buttonWho = Button(self.labelToolbar,
                                 text = "List Users",
                                 command = lambda : self.requestInfo('who'))
        self.buttonWho.grid(row=3, column=0, padx=10, pady=5)

        # poem button
        self.buttonPoem = Button(self.labelToolbar,
                                 text = "Poem",
                                 command = lambda : self.requestInfo('p',self.entryPoem.get()))
        self.buttonPoem.grid(row=4, column=0, padx=10, pady=5)

        # poem entry
        self.entryPoem = Entry(self.labelToolbar)
        self.entryPoem.grid(row=4, column=1, padx=10, pady=5)

        # time button
        self.buttonTime = Button(self.labelToolbar,
                                 text = "Current Time",
                                 command = lambda : self.requestInfo('time'))
        self.buttonTime.grid(row=5, column=0, padx=10, pady=5)

        # search button
        self.buttonSearch = Button(self.labelToolbar,
                                 text = "Search Word",
                                 command = lambda : self.requestInfo('?', self.entrySearch.get()))
        self.buttonSearch.grid(row=6, column=0, padx=10, pady=5)

        # search entry
        self.entrySearch = Entry(self.labelToolbar)
        self.entrySearch.grid(row=6, column=1, padx=10, pady=5)

        # image upload button
        self.buttonImage = Button(self.labelToolbar, text="Upload Image",
                                  command = lambda : self.uploadImage())
        self.buttonImage.grid(row=7, column=0, padx=10, pady=5)

        # encrypt switch
        # self.buttonEncrypt = Button(self.labelToolbar, text="Encrypt")
        # self.buttonEncrypt.grid(row=8, column=0, padx=10, pady=5)

        # state label
        self.labelState = Label(self.labelToolbar, text=self.state)
        self.labelState.grid(row=9, column=0, padx=10, pady=5)

        # textCons config  
        self.textCons.config(state = DISABLED)
  
    # function to basically start the thread for sending messages
    def sendButton(self, msg):
        self.textCons.config(state = DISABLED)
        self.my_msg = msg
        self.entryMsg.delete(0, END)

    def requestInfo(self, action, parameter=None):
        # self.textCons.config(state = DISABLED)
        if parameter == None:
            self.my_msg = action
        else:
            self.my_msg = action + parameter
            self.entryConnect.delete(0, END)
            self.entryPoem.delete(0, END)
            self.entrySearch.delete(0, END  )

    def uploadImage(self):
        image_path = fd.askopenfilename()
        with open(image_path, "rb") as image:
            image_str = base64.b64encode(image.read()).decode('utf-8')
            self.my_msg = "i " + image_str

    def updateState(self):
        self.state = self.sm.get_state()
        stateMeanings = {0: "Offline", 1: "Connected", 2: "Logged In", 3: "Chatting"}
        self.labelState.config(text=stateMeanings[self.state])
        if self.state == 2:
            self.labelBottom.config(background="#66CCFF")
        elif self.state == 3:
            self.labelBottom.config(background="#39C5BB")


    def proc(self):
        while True:
            read, write, error = select.select([self.socket], [], [], 0)
            peer_msg = []
            if self.socket in read:
                peer_msg = self.recv()
            if len(self.my_msg) > 0 or len(peer_msg) > 0:
                # if status == CHATTING:
                self.system_msg += self.sm.proc(self.my_msg, peer_msg)
                self.my_msg = ""
                self.textCons.config(state = NORMAL)
                self.textCons.insert(END, self.system_msg +"\n\n")      
                self.textCons.config(state = DISABLED)
                self.textCons.see(END)
                self.updateState()
                # if status == LOGGEDIN:
                

    def run(self):
        self.login()

if __name__ == "__main__": 
    g = GUI()
