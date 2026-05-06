import sys, os, time, openpyxl, PyQt5.QtGui, shutil, win32api, win32print
from transliterate import translit

from PyQt5.QtWidgets import (QWidget, QApplication, QLineEdit,
                             QVBoxLayout, QPushButton, QStatusBar,
                             QTextEdit, QLabel, QMessageBox,
                             QHBoxLayout, QFormLayout, QCheckBox,
                             QDoubleSpinBox)

from PyQt5.QtCore import pyqtSignal, pyqtSlot, QObject, QLocale
from PyQt5.QtGui import *

class addWindow(QWidget):
    addQuery = pyqtSignal(str)
    editAmount = pyqtSignal (str, str, float)
    
    def __init__(self):
        super().__init__()
        self.initUI()
    def initUI(self):
        self.setWindowTitle('scan the code to add')

        self.curam = 0
        
        cbox = QVBoxLayout()
        
        self.itemgot = False
        
        self.lbl1 = QLabel(self)
        self.lbl1.setText('Code:')

        self.lbl2 = QLabel(self)
        self.lbl2.setText('Add amount:')

        self.lbl3 = QLabel(self)
        self.lbl3.setText('Item Name:')

        self.lbl4 = QLabel(self)
        self.lbl4.setText('Current amount:')

        self.le1 = QLineEdit(self) #code
        self.le2 = QLineEdit(self) #amount
        self.le3 = QLineEdit(self) #name
        #self.le4 = QLineEdit(self)
        font = QFont("Times",12,False)
        self.lbl1.setFont(font)
        self.lbl2.setFont(font)
        self.lbl3.setFont(font)

        cbox.addWidget(self.lbl1)
        cbox.addWidget(self.le1)
        cbox.addWidget(self.lbl2)
        cbox.addWidget(self.le2)
        cbox.addWidget(self.lbl3)
        cbox.addWidget(self.le3)
        cbox.addWidget(self.lbl4)

        self.setLayout(cbox)

        self.le1.returnPressed.connect(self.sendaddQuery)

        self.le2.returnPressed.connect(self.amReturnHandler)
        self.le3.returnPressed.connect(self.le2.setFocus)
        

        
        
    def sendaddQuery(self):
        
        code = self.le1.text()
        if code == '':
            QMessageBox.information(self, 'CodeError',
                                        'please enter valid code')
        else:
            self.addQuery.emit(code)
            
    def getaddItem(self,name,am):
        print('item got')
        #print('name is', name)
        self.itemgot = True
        if not (name == ''):
            #print('item name is',name)
            self.le3.setText(name)
            self.le3.setReadOnly(True)
            if am>5000:
                am = 0
            

            print('item curam is', am) 
            self.curam = am
            #print('le2 text set')
            stram = 'Current amount: ' + str(am)
            self.lbl4.setText(stram)
            self.le2.setFocus()
            
        else:
            self.lbl4.setText('No such item yet.')
            self.le3.setReadOnly(False)
            self.le3.setFocus()
            
        
        #print('lbl3 text set')
    def amReturnHandler(self):
        newam = self.le2.text()
        
        name = self.le3.text()
        if name =='':
            self.le3.setFocus()
            QMessageBox.information(self, 'NameError',
                                    'please enter a name')
        else:
            
        
            
            try:
                #print('names good', name)
                code = self.le1.text()
                print('codes good',code)
##                if newam[0] == '+':
##                    newam = self.curam + float(newam[1:])
##                else:
##                    newam = float(newam)
                newam = float(newam)
                print('newam good',newam)
                    
                self.editAmount.emit(code,name,newam)
                print('signal emitted')
            except ValueError:
                QMessageBox.information(self, 'AmountError',
                                        'please enter valid amount')      

        

class LookupWindow(QWidget):
    ##edit button
    
    searchQuery = pyqtSignal(str) # signal to seek the product
    newgoodSignal = pyqtSignal(dict) # signal with new product parameters
    
    def __init__(self,colnames):
        super().__init__()
        #self.colnames = colnames[1:-1]
        self.colnames = colnames[1:]

        self.initUI()
        

    def initUI(self):
        
        QLocale.setDefault(QLocale(QLocale.English, QLocale.Canada))
        self.lblList = []
        self.lineList = []
        

        self.setWindowTitle('scan the code')
        #____________________________________________

        
        leftBox = QVBoxLayout()
        rightBox = QVBoxLayout()

        self.statelbl = QLabel(self)
        self.nolbl = QLabel(self) 
        self.codelbl = QLabel(self)
        self.codelbl.setText('Barcode')
        self.codeline = QLineEdit(self) 
        
        leftBox.addWidget(self.statelbl)
        leftBox.addWidget(self.codelbl)

        rightBox.addWidget(self.nolbl) # plug so that the columns don't desync
        rightBox.addWidget(self.codeline)

        #print('Gonna print lines from colnames', self.colnames)

       for i,j in enumerate(self.colnames):
            self.lblList.append(QLabel(self))
            self.lblList[i].setText(j)
            
            self.lineList.append(QLineEdit(self))

            leftBox.addWidget(self.lblList[i])
            rightBox.addWidget(self.lineList[i])

            self.lineList[i].setReadOnly(True)
            
            
            
        

        #____________________________________________
        

        for i in range(len(self.colnames))[:-1]:            
            self.lineList[i].returnPressed.connect(self.lineList[i+1].setFocus)
            
        self.lineList[-1].returnPressed.connect(self.sendAbsent)
       
        hBox = QHBoxLayout()

        hBox.addLayout(leftBox)
        hBox.addLayout(rightBox)
        self.setLayout(hBox)

        self.codeline.returnPressed.connect(self.sendQuery)
        self.codeline.setFocus()
        
    def refresh(self):
        self.codeline.setFocus()
        self.codeline.setText('')
        
        for i in range(len(self.colnames)):
            self.lineList[i].setText('')
            self.lineList[i].setReadOnly(True)
        

    def sendQuery(self): #?
        a = self.codeline.text()
        self.searchQuery.emit(a)
        
    

    def showPresent(self,oldGood):
        self.statelbl.setText(oldGood['code']+' found!')

        for i in range(len(self.colnames)): 
            self.lineList[i].setText(str(oldGood[self.colnames[i]]))
            
        
    def addAbsent(self):
        
        

        ## If the format is wrong, delete the line and produce error

        

        for i in range(len(self.colnames)): 
            self.lineList[i].setText('')
            self.lineList[i].setReadOnly(False)

            #self.lineList[self.s_line].setText(str(self.cur_s))
            #self.lineList[self.ss_line].setText(str(self.cur_ss))
                
        self.lineList[0].setFocus()

        #        self.nameline.setFocus()
        #        self.nameline.returnPressed.connect(self.priceline.setFocus)
        #        self.priceline.returnPressed.connect(self.amountline.setFocus)
        #        self.amountline.returnPressed.connect(self.sendAbsent)

        #        self.nameline.setText('')
        #        self.priceline.setText('')
        #        self.amountline.setText('')
        #
        #        self.nameline.setReadOnly(False)
        #        self.priceline.setReadOnly(False)
        #        self.amountline.setReadOnly(False)



        
        
    def sendAbsent(self):
##        print('sendAbsent initiated!!')
        
        newGood = {}
        newGood['code'] = self.codeline.text()

        for i in range(len(self.colnames)): 
            newGood[self.colnames[i]]=self.lineList[i].text()
            ##maybe include codeline in linelist
##        print('absentGood read from lines', newGood)

        newGood['addtime'] = strftime("%y%b%d/%H:%M:%S.")
        
        self.newgoodSignal.emit(newGood)
        self.statelbl.setText(newGood['name']+' added!')
        
        self.cur_s = int(self.lineList[self.s_line].text())
        self.cur_ss = int(self.lineList[self.ss_line].text())

        self.refresh()

##        print('sendAbsent finished!!')


class cancelWindow(QWidget):
    cancelSig = pyqtSignal(str)
    def __init__(self):
        super().__init__()
        self.initUI()

    def initUI(self):
        QLocale.setDefault(QLocale(QLocale.English, QLocale.Canada))
        
        #self.decAmLbl = QLabel(self)
        self.decCodeLbl = QLabel(self)
        

        #self.decAmLbl.setText('Enter amound')
        self.decCodeLbl.setText('Enter the barcode')
                
        #self.decAm = QLineEdit(self)
        self.decCode = QLineEdit(self)

        #self.decAm.setText('AmLbl')

        leftBox = QVBoxLayout()
##        leftBox.addWidget(self.decAmLbl)
        leftBox.addWidget(self.decCodeLbl)
                
        rightBox = QVBoxLayout()
##        rightBox.addWidget(self.decAm)
        rightBox.addWidget(self.decCode)

        hBox = QHBoxLayout()
        hBox.addLayout(leftBox)
        hBox.addLayout(rightBox)
        
##        self.decAm.returnPressed.connect(self.decCode.setFocus)
        
        
        self.decCode.returnPressed.connect(self.sendDec)
        # call a different class' method on enter

        self.setLayout(hBox)
        self.setWindowTitle('Subtract the product')
        
        
    def sendDec(self):
##            am = float(self.decAm.text())
            code = self.decCode.text()
                        
##            print('about to emit cancelSig')
            self.cancelSig.emit(code) 
##            print('cancelSig emitted!')
    

        

class AuxWindow(QWidget):
    newDefined = pyqtSignal(dict)    
    
    def __init__(self):
        super().__init__()

        self.initUI()

    def initUI(self):
        QLocale.setDefault(QLocale(QLocale.English, QLocale.Canada))       
        
        self.codelbl = QLabel(self)
        self.namelbl = QLabel(self)
        self.pricelbl = QLabel(self)

        self.codelbl.setText('Barcode')
        self.pricelbl.setText('Enter the price')
        self.namelbl.setText('Enter product name')
        
        self.newcode = QLineEdit(self)
        self.newname = QLineEdit(self) #string for the new name
        self.newprice = QLineEdit(self) #string for the new price
        self.newprice.setValidator(QDoubleValidator(0,1000,2))
        
        '''
        leftBox = QVBoxLayout()
        leftBox.addWidget(self.codelbl)
        leftBox.addWidget(self.namelbl)
        leftBox.addWidget(self.pricelbl) #new window layout
                
        rightBox = QVBoxLayout()
        rightBox.addWidget(self.newcode)
        rightBox.addWidget(self.newname)
        rightBox.addWidget(self.newprice) #new window layout
        

        hBox = QHBoxLayout()
        hBox.addLayout(leftBox)
        hBox.addLayout(rightBox)
        '''

        self.wticker = QCheckBox('Sell by weight', self)
        vForm = QFormLayout()
        vForm.addRow(self.codelbl,self.newcode)
        vForm.addRow(self.namelbl,self.newname)
        vForm.addRow(self.pricelbl,self.newprice)
        
        vForm.addRow(self.wticker)
##        
        
        self.newname.returnPressed.connect(self.newprice.setFocus)
        
        self.newprice.returnPressed.connect(self.PriceFormatCheck) ##get rid of this
        self.wticker.stateChanged.connect(self.tickerFocus)
        # call a different class' method on enter

        self.setLayout(vForm)

        self.setWindowTitle('Enter price and name')
        #self.show()
    
    def tickerFocus(self):
        if self.newname.text()=='':
            self.newname.setFocus()
        else:
            self.newprice.setFocus()
            
    def PriceFormatCheck(self):
        
        
        try:
            float(self.newprice.text())
            self.on_lineEdits_filled()
        except ValueError:
##            print('price slot value error')
            QMessageBox.information(self, 'PriceError',
                                        'price must be a number')
            self.newprice.setText('')
            self.newprice.setFocus()
            #self.PriceFormatCheck()

        
                
        
    def on_lineEdits_filled(self):
##        print ('starting on_lineEdits_filled')
        newGood = {}
        newGood['price'] = float(self.newprice.text())
#        newGood['price'] = self.newprice.value()
        newGood['code'] = self.newcode.text()
        newGood['name'] = self.newname.text()
        #newGood['engname'] = translit(newGood['name'],'ru', reversed = True)
        
        if self.wticker.isChecked():
            newGood['type'] = 'wt'
        else:
            newGood['type'] = 'it'

        

        '''
        try:
            QMessageBox.information(self, 'PriceError',
                                    'price must be number')
        except Exception as e:
            print("ExHandl started")
            exc_type, exc_obj, exc_tb = sys.exc_info()
            fname = os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
            print(exc_type, fname, exc_tb.tb_lineno)

        '''

            
        #newGood['price'] = float(self.newprice.text())
        newGood['amount'] = 99999 ##plug
        #newGood['engname'] = self.newname.text()
        
##        print('about to emit newDefined')
        self.newDefined.emit(newGood) 
##        print('newDefined emitted!')
       


class CentralWindow(QWidget):

    goodPresent = pyqtSignal(dict)
    goodAbsent = pyqtSignal()
    addResponse = pyqtSignal(str,float)
    
    #sendColnames = pyqtSignal(list)
    
    def __init__(self):
        super().__init__()
        

        self.initUI()

    def initUI(self):
        #Reading from file


        sb = QStatusBar(self)
        
        #self.codlbl.setWordWrap(True)
        
        self.totprix = 0
        self.purchList = []
        self.purchHistory = []
        self.wtcheckdone = False
        self.justAdded = []
        
        

        self.code_le = QLineEdit(self)
        
        self.am_le = QLineEdit(self)
        self.am_le.setText('1')

        font = QFont("Times",12,False)
        self.am_le.setFont(font)
        self.code_le.setFont(font)

        self.codlbl = QLabel(self) #available barcodes
        self.codlbl.setText('Code:')
        self.codlbl.setFont(font)

        self.amlbl = QLabel(self) #available amounts
        self.amlbl.setText('Amount:')
        self.amlbl.setFont(font)
        
        self.cancelBtn = QPushButton('Remove')
        self.addbtn = QPushButton('Add product', self)
        self.LookUpBtn = QPushButton('LookUp', self)
        
        vbox = QVBoxLayout()
        #vbox = QFormLayout()
        vbox.addStretch(1)
        vbox.addWidget(self.addbtn)
        vbox.addWidget(self.cancelBtn)
        vbox.addWidget(self.LookUpBtn)
        vbox.addWidget(self.codlbl)
        #vbox.addRow('Barcode',self.code_le)
        vbox.addWidget(self.code_le)
        vbox.addWidget(self.amlbl)
        vbox.addWidget(self.am_le)
        
        vbox.addWidget(sb)
        
        self.recText = QTextEdit(self)
        font = QFont("Times",14,False)
        self.recText.setFont(font)
        self.prinText = ''
        
        self.recText.setReadOnly(True)        

        hbox = QHBoxLayout()
        hbox.addStretch()
        hbox.addLayout(vbox)
        hbox.addWidget(self.recText)
        
        self.setLayout(hbox)

        #code = self.code_le.text()
        #am = float(self.am_le.text())
        
        
        self.worklist = fullprice()
        self.worklist.getdata() #read the entire spreadsheet
        #self.worklist.wbopenWarn.connect(self.on_wbopenWarn)
        #print ('codelist is', self.worklist.barcodes)
        #print('rowdict is', self.worklist.rowdict)
        #self.codlbl.setText(', '.join(self.worklist.barcodes))
        statustr = str(len(self.worklist.pardicts['price'].keys())) + \
                   ' total products'
        #statustr = str(type(self.worklist.codes))
        

        
        
        self.queryWidget = AuxWindow()
        self.queryWidget.newDefined.connect(self.on_newDefined)
        self.queryWidget.newDefined.connect(self.wt_itcheck)
        
        publicnames = ['code','name','price','size','shelf','amount']
        #self.searchWidget = LookupWindow(self.worklist.colnames)
        self.searchWidget = LookupWindow(publicnames)
        self.searchWidget.searchQuery.connect(self.listSearch)
        self.goodAbsent.connect(self.searchWidget.addAbsent)
        self.goodPresent.connect(self.searchWidget.showPresent)
        self.searchWidget.newgoodSignal.connect(self.on_newDefined)

        self.addThing = addWindow()
        self.addThing.addQuery.connect(self.sendaddResponse)
        self.addResponse.connect(self.addThing.getaddItem)
        self.addThing.editAmount.connect(self.syncnewAmount)

        
        self.cancelWidget = cancelWindow()
        self.cancelWidget.cancelSig.connect(self.cancelGood)

        self.code_le.returnPressed.connect(self.checkCode)
        self.am_le.returnPressed.connect(self.am_leReturnHandler)


        self.LookUpBtn.clicked.connect(self.searchWidget.show)
        self.cancelBtn.clicked.connect(self.showCancel)
        self.addbtn.clicked.connect(self.showAdd)
        #self.cancelBtn.clicked.connect(self.cancelWidget.show)

        
        #self.btn.clicked.connect(self.receiptFinalize)
        #self.sendColnames.connect(self.searchWidget.getColnames)
        #self.sendColnames.emit(self.worklist.colnames)

        
        sb.showMessage(statustr)
        self.setGeometry(400,400,400,400)
        self.setWindowTitle('IlyaPOS')
        self.show()
        self.raise_()
    def syncnewAmount(self,code,name,am):
        print('syncbewamount started')
        if code in self.worklist.barcodes:
            print('theres such good',self.worklist.pardicts['amount'][code])

            try:
                oldam = float(self.worklist.pardicts['amount'][code])
            except ValueError:
                oldam = 0
            print('oldam is', oldam, type(oldam))
            if oldam>5000:
                self.worklist.pardicts['amount'][code] = am
            else:
                self.worklist.pardicts['amount'][code] = oldam + am
            print('newam is', self.worklist.pardicts['amount'][code])
            
        else:
            self.worklist.barcodes.append(code)
            self.worklist.pardicts['amount'][code] = am
            self.worklist.pardicts['name'][code] = name
            
        #print('about to add')
        #print('plist', self.purchList)
        self.purchList = []
        tup = (code,-am)
        print('tup is', tup)
        self.purchList.append(tup)
        #print('plist', self.purchList)
        self.purch_to_tt()

        print('adding recorded')

        self.worklist.unsynced.append(code)
        self.worklist.synchro()
        self.purchList = []
        
        self.addThing.hide()
        

        self.code_le.setFocus()
            
        
    def sendaddResponse(self, code):
        print('composing addresponse')
        if code in self.worklist.barcodes:
            name = self.worklist.pardicts['name'][code]
            am = self.worklist.pardicts['amount'][code]
        else:
            name = None
            am = 0
        try:
            am = float(am)
            self.addResponse.emit(name,am)
        except ValueError:
            self.addResponse.emit(name,0)
        print('addresponse sent!')
        
    def showAdd(self):
        self.addThing.show()
        self.addThing.raise_()
        
        self.addThing.le1.setText('')
        self.addThing.le2.setText('')
        self.addThing.le3.setText('')
        self.addThing.lbl4.setText('')
        
        self.addThing.le1.setFocus()
        
    def showCancel(self):
        self.cancelWidget.show()
        self.cancelWidget.raise_()
       
        
    def on_wbopenWarn(self):
        QMessageBox.information(self, 'Permission Error',
                                'Please close the spreadsheet')
        
        
    def am_leReturnHandler(self):
        #print('starting am_leReturnHandler')
        am = self.am_le.text()
        code = self.code_le.text()
        if am == '':
            print('empty amount')
            QMessageBox.information(self, 'Amount Error',
                                    'Please enter valid amount')
        elif code == '':
            print('empty code')
            self.code_le.setFocus()
        elif code not in self.worklist.barcodes:
            self.code_le.setFocus()            
        else:
            #self.checkCode()
            self.wt_itcheck()
            
	    
		

    def cancelGood(self, code):
##        print('am,calcelcode is', code)
##        self.code_le.setText(str(code))
##        self.am_le.setText('-'+str(am))
##        self.addtolists()

        try: # remove the position if there was a product
            match = self.purchList.index([x for x in self.purchList if x[0] == code][0])
            del self.purchList[match]
            
            if code in self.justAdded:
                #erase from face of earth and out of all lists
                
                self.worklist.barcodes.remove(code)
                
                for i in self.worklist.colnames[1:-1]:
                    try:
                        del self.worklist.pardicts[i][code]                    
##                        print('deleting column',i)
                        
                    except KeyError: ## Remove what's there, and choose, when to turn to default
                        pass
                
                
            
            self.listtotext()
            self.cancelWidget.decCode.setText('')
            self.cancelWidget.hide()
            self.code_le.setFocus()
                
        except IndexError:       # do nothing if there wasn't such product
            QMessageBox.information(self, 'Code not found',
                                       "This item isn't in a receipt yet")
        # clear the fields, focus on barcode window
        #or show a new window with two fields

        #remove from the list if subtracting more than present

        

        #display returnpressed connection
    def listSearch(self, kod): #is there a barcode in the dict
        '''
        seek the barcode in the dict and return the result
        '''
        if (kod in self.worklist.pardicts['price']):
##            print('There is one!!')
            foundGood = {}
            foundGood['code'] = kod
##            print ('code is', kod)

            #for i in self.worklist.colnames[1]:
            for i in self.worklist.colnames[1:]: 
##                print('looking up', i)
                foundGood[i] = self.worklist.pardicts[i][kod]
     
            try:
                self.goodPresent.emit(foundGood)
            #print('goodPresent emitted!!')
            except Exception as e:
            #print("ExHandl started")
                exc_type, exc_obj, exc_tb = sys.exc_info()
                fname = os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
                print(exc_type, fname, exc_tb.tb_lineno)
            
        else:
##            print('no such good!!')
            self.goodAbsent.emit()

            
    def listtotext(self): 
        '''
        format the receipt text from the purchase list
        '''
        #print('Starting listtotext')

        self.recText.clear()
        self.recText.setPlainText('***Slavic Deli Store*** \n ')
        self.totprix = 0        
        
        for i in self.purchList:
            cod = i[0]
            am =  i[1]

            name = str(self.worklist.pardicts['name'][cod])
            price = str(self.worklist.pardicts['price'][cod])

            line = "{:<8}".format(name) #name
            line += ' '
            line += "{:<6}".format(price) #ind price
            line += ' '
            line += "{:<3}".format(str(am)) 
            line += ' '
            line += "{0:.2f}".format(am * float(price))
            
            self.recText.append(line)
            self.totprix += am * float(price)

        line = "{:<17}".format('Total:')
        line += ' '
        line += "{0:.2f}".format(self.totprix)

        self.recText.append('\n'+line+'\n')
        self.recText.append(str(time.ctime()))

        self.code_le.setText('')

    
        

        

    def checkCode(self):
        self.wtcheckdone = False
        #Checking the code, and then either adding to purchase, or opening the "create product" window
        '''
            choosing path whether the code is in the lists
            ot needs to be added
        '''
        code = self.code_le.text()
        #print ('running checkCode')
        if code == '':
            print('empty code, finalizing')
            self.receiptFinalize()
        else:
            #print ('code not empty', code)
            '''
            if (code[0] == '0'):
                print('starts with zero')
                if (code not in self.worklist.barcodes):
                    print('absent from list')
                    if (code[1:] in self.worklist.barcodes):
                        print ('fixed code present')
            '''
             
            
            if (code[0] == '0') and (code not in self.worklist.barcodes) and (code[1:] in self.worklist.barcodes) and (len(code)>4):
                
                code = code[1:]
                self.worklist.zerofix.append(code)
                #print ('adding to zerofix', code)

                self.code_le.setText(code)
                
    

            #print ('code now is', code)
            try:
                name = self.worklist.pardicts['name'][code]
                price = float(self.worklist.pardicts['price'][code])
                self.wt_itcheck()
            except (ValueError,KeyError,TypeError):
                self.openNewWindow()
        
        '''    
        elif (code in self.worklist.barcodes) and (self.worklist.pardicts['name'][code] != None) and (self.worklist.pardicts['price'][code] != None): 
            self.wt_itcheck()
        else:
#            print('No such code!!', type(code), code)
            
            self.openNewWindow()
'''
            
    def wt_itcheck(self):
        
        #checking whether should be counted by weight or by item
       
        #print('starting wt_itcheck')
        code = self.code_le.text()
        if self.worklist.pardicts['type'][code] == None:
            self.worklist.pardicts['type'][code] = 'it'
            self.addtolists()
        elif self.wtcheckdone or self.worklist.pardicts['type'][code] == 'it':
##            print('immediately add path,', self.wtcheckdone, self.worklist.pardicts['type'][code])
            
            self.addtolists()
        else:
            #print('gotta clarify weight')
            self.am_le.setText('')
            self.am_le.setFocus()
            self.wtcheckdone = True
            #QMessageBox.information(self, 'Sell by weight',
            #                           'Please enter weight')
            ##enter weight warning
            

    def addtolists(self): # add the existing product to the purchase list 
        '''
        adding the line to receipt on enter. Two lists: with history, and with total

        lists are modified on enter, text field is written from scratch
        '''

            
        self.wtcheckdone = False
        code = self.code_le.text()
        if self.worklist.pardicts['type'][code] == 'wt':
            am = round(0.001 * float(self.am_le.text()),3)
##            print('weight is',am,'grams')
        else:
            am = float(self.am_le.text()) #adding the string values to variables

        
        
        
        price = self.worklist.pardicts['price'][code]
        name = str(self.worklist.pardicts['name'][code]) # extract price and name from pricelist
        newtup = (code,am)
        
        self.purchHistory.append(newtup) # add to history to "rewind"

        #print('in addtolists purchHistory =', self.purchHistory)       
        
        try: # add to total if there is such a good 
            match = self.purchList.index([x for x in self.purchList if x[0] == code][0])
            newam = am + self.purchList[match][1]
            if newam>0:
                newtup = (code,newam)
                self.purchList[match] = newtup
            else:
##                print('about to delete', self.purchList[match])
                del self.purchList[match]
                
        except IndexError:       #add a new product if it's not in the pricelist
            self.purchList.append(newtup)

        

        self.am_le.setText('1')
        self.code_le.setFocus()
        
        self.listtotext() #print updated list to textfield
        
    def openNewWindow(self): #show small "add product" window 
        code = self.code_le.text()
        
        print('openNewWindow started')
        self.queryWidget.show()
        
        self.queryWidget.raise_()
        self.queryWidget.newcode.setText(code)
        
        if int(code)<800:
##           print('int(code)is', int(code))
           self.queryWidget.wticker.setChecked(True)
        else:
            self.queryWidget.wticker.setChecked(False)
            
##        print('widget shown')

        self.queryWidget.newname.setFocus()
        
        '''
        if (code in self.worklist.pardicts['price']) and\
           (self.worklist.pardicts['price'][code] != None):
            print('yesprice')            
            self.queryWidgetnewprice.setText(str(\
                self.worklist.pardicts['price'][code]))
        '''

        
        
        try:            
            self.queryWidgetnewprice.setText(str(float(\
                self.worklist.pardicts['price'][code])))
        except (ValueError,TypeError,KeyError,AttributeError):            
            pass

        
##        except Exception as e:
##            print("ExHandl started")
##            exc_type, exc_obj, exc_tb = sys.exc_info()
##            fname = os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
##            print(exc_type, fname, exc_tb.tb_lineno)
        
        if (code  in self.worklist.pardicts['name']) and\
           (self.worklist.pardicts['name'][code] != None):
            self.queryWidget.newname.setText(str(\
                self.worklist.pardicts['name'][code]))
            self.queryWidget.newprice.setFocus()
            
        
        
        '''
        try:
            self.queryWidget.newDefined.connect(self.on_newDefined)
        except Exception as e:
            print("ExHandl started")
            exc_type, exc_obj, exc_tb = sys.exc_info()
            fname = os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
            print(exc_type, fname, exc_tb.tb_lineno)
        '''
    def on_newDefined(self, newGood): 
        '''
        Adding new product to the lists in memory, or edit the old product
        '''
        #print('starting on_newDefined')
        self.queryWidget.newname.setFocus()
        self.queryWidget.hide()
        self.queryWidget.newprice.setText('')
        self.queryWidget.newname.setText('')
        newKod = newGood['code']

        self.justAdded.append(newKod)

        if not (newKod in self.worklist.barcodes):
##            print('on_newDefined:adding branch')
            self.worklist.barcodes.append(newKod)
        else:
##            print('on_newDefined:editing branch')

            
           
        
##        print('newGood is',newGood)
            pass
        for i in self.worklist.colnames[1:-1]:
            try:
##                print('updating column',i)
##                print('with value',newGood[i])
                try:
                    self.worklist.pardicts[i][newKod] = float(newGood[i])
                except ValueError:
                    self.worklist.pardicts[i][newKod] = newGood[i]
            except KeyError: ## Refresh what's there, pick when to make default
                pass

        #self.worklist.unsynced.append(newKod)
        '''
        self.worklist.pardicts['name'][newGood['code']] = newGood['name']
        self.worklist.pardicts['price'][newGood['code']] = newGood['price']
        self.worklist.pardicts['amount'][newGood['code']] = newGood['amount']
        self.code_le.setText(newGood['code'])
        '''
        
        '''    
        try
        float thing
        except ValueError
        don't float thing
        '''
        
        ###self.addtolists()
        '''
        try:
           self.addtolists()
        except Exception as e:
            #print("ExHandl started")
            exc_type, exc_obj, exc_tb = sys.exc_info()
            fname = os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
            print(exc_type, fname, exc_tb.tb_lineno)
        #self.codlbl.setText(', '.join(self.worklist.codes))
        #self.addtolists()
        '''
        #set mainwindow lineedit fields to new values and addtolists
        
        

        #add to "new" table - mb later
    def purch_to_tt(self):
        '''
        I think that's recording the purchase to today's table
        '''


        ##add the column "purchase or cancel"
        print('purch_to_tt: called')
        foods = self.purchList 
        print('purch_to_tt: Purchlist ', self.purchList)
        tt_name = time.strftime("%d%b%y") + 'table.xlsx'
        try:
            tt_wb = openpyxl.load_workbook(tt_name)
            print("FIle was there!")
            justcr = False
        except FileNotFoundError:
            justcr = True
            tt_wb = openpyxl.Workbook()
            sheet = tt_wb.active
            sheet.title = 'Sheet1'
            tt_wb.save(tt_name)
        print('purch_to_tt: Opentable tried')    
        tt_ws = tt_wb.get_sheet_by_name("Sheet1")
        if justcr: ##i presume that table is empty only if just created
            ##better check would be "if first cell is empty"
            count = 1
        else:
            count = tt_ws.max_row+1
        print('purch_to_tt: count is', count)
        ##if count
        for dummy in range(len(foods)):
            print("dummy =",dummy)
            tt_ws.cell(row = count+dummy, column = 1).value = foods[dummy][0]
            tt_ws.cell(row = count+dummy, column = 2).value = foods[dummy][1]
            #tt_ws.cell(row = count+dummy, column = 3).value = int(time.time())
            tt_ws.cell(row = count+dummy, column = 3).value = str(time.strftime("%H:%M:%S"))
        tt_wb.save(tt_name)
        #open spreadsheet for writing
        #for each purchase element, write code-amount-time
        #close spreadsheet
        

    #Assigning a text receipt to record in today's table
    def receiptFinalize(self):
        print('starting receiptFinalize')
        
        
        textOutput = self.recText.toPlainText()
        
        recfile = open('receipt.txt', 'w') #printing the paper receipt
        recfile.write(textOutput)
        recfile.close()

        print('in receiptFinalize textfile written')

        #composing thermal printer text
        self.prinText='***Slavic Deli Store*** \n\n'+ str(time.ctime()) +'\n\n'
               
        
        for i in self.purchList:
            cod = i[0]
            am =  i[1]
            name = translit(str(self.worklist.pardicts['name'][cod]),'ru', reversed = True)
            #name = str(self.worklist.pardicts['engname'][cod])
            price = str(self.worklist.pardicts['price'][cod])

            line = "{:.8}".format(name) #name
            line += ' '            
            line += "{:.3}".format(str(am)) 
            line += ' '
            line += "${0:.2f}".format(am * float(price))
            line+='\n'
            
            self.prinText += line
            
        line = '\nTotal: '+ "{0:.2f}".format(self.totprix) + '\n\n\n\n\n'

        self.prinText = self.prinText + line
        #self.prinText += '*' #printer moves last line to the beginning, no idea why

##        print ('actual Printext is', self.prinText)
        
##        try:            
        p = win32print.OpenPrinter("POS-58")
        win32print.StartDocPrinter(p, 1, ("TestJob", None, "RAW"))
        data = self.prinText.encode('UTF-8')
##        print('data sent to printer is', data)
        win32print.WritePrinter(p, data)
        win32print.EndDocPrinter(p)
        win32print.ClosePrinter(p)
        self.prinText=''

##        except Exception as e:
##            print("ExHandl started")
##            exc_type, exc_obj, exc_tb = sys.exc_info()
##            fname = os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
##            print(exc_type, fname, exc_tb.tb_lineno)

        print('receipt finalized')

        #this loop updates amounts of goods
        for i in self.purchList:
            self.worklist.unsynced.append(i[0])
            cod = i[0]
            am =  i[1]
            if (self.worklist.pardicts['amount'][cod] == None):
##                print ('no amount of', cod)
                self.worklist.pardicts['amount'][cod] = 9999
                
            elif (cod in self.worklist.pardicts['amount']):
##                print ('found amount of', cod)
##                print (self.worklist.pardicts['amount'][cod])
##                print (type(self.worklist.pardicts['amount'][cod]))
##                print ('will subtract from amount:', am)
                self.worklist.pardicts['amount'][cod] = float(self.worklist.pardicts['amount'][cod]) - am
                #print ('new amount', self.worklist.pardicts['amount'][cod])
            else:
                #print ('no amount of', cod)
                self.worklist.pardicts['amount'][cod] = 9999
                
        
                
        #print('in receiptFinalize amounts updated')
                
        
        #print(self.purchList)

        
        self.purch_to_tt()
        #print('purch_to_tt done')
        self.worklist.synchro()
        #print('synchro done')
        self.recText.setText('***Slavic Deli Store***') #this should be in the beginning, but how to define it?
        self.purchList = []

        self.code_le.setFocus()
        
        
    
        
        
class fullprice():
    #wbopenWarn = pyqtSignal()
    def __init__(self):

        self.colnames = []
        self.rowdict = {}
        self.pardicts = {}
        self.barcodes = []
        self.unsynced = []
        self.zerofix=[]
        self.qtity = 0
    def getdata(self):
        #wbname = 'testprice.xlsx'
        #wbname ='C:\Users\Ilya\Dropbox\SlavicStore Changes\FullPrice'
        wbname = 'FullPrice.xlsx'

        ##make a copy if there isn't one
        
        print('making a copy of today pricelist')
        backupname = time.strftime("%d%b%H%M") + wbname
        
        if not os.path.isfile(backupname):
            shutil.copyfile(wbname,backupname)
        else:
            pass
##            print('pricelist copy already there!')
        
        print('starting fullprice getdata')
        wb = openpyxl.load_workbook(wbname)
        print ('reading', wbname)
        ws = wb.get_sheet_by_name("Sheet1")

        #print('maxrow/column is', ws.max_row, ws.max_column)

        #All the list goes into a single list, that's the coder I am
        wb_array = [[] for dummy in range(ws.max_column)]
        
        for j in range (1, ws.max_column+1):
            if ws.cell(row = 1, column = j).value != None:                    
                
                self.colnames.append(ws.cell(row = 1, column = j).value)
                #print ('reading',ws.cell(row = 1, column = j).value,'column')
                for i in range(2, ws.max_row+1):                    
                    #print('row',i)
                    wb_array[j-1].append(ws.cell(row = i, column = j).value)
                
                      
            
            
        
        for i,j in enumerate(wb_array[0]):
            self.rowdict[str(j)] = i+2
            self.barcodes.append(str(j))

        self.qtity = len(self.barcodes)
            
        #was self.barcodes = wb_array[0]
        
        wb_array.pop(0)
        #print('colnames are',self.colnames)

        for i in self.colnames[1:]:
            self.pardicts[i] = dict(zip(self.barcodes,
                                        wb_array[self.colnames.index(i)-1]))
        #print('Codelist is', self.barcodes)

              

    def synchro(self):
        print('beginning synchro')
        
        rowstochange = []
        namestochange = []
        freshtoadd = []

        addrows = {}

        for rowcode in self.unsynced:
            #print ('checking good', self.pardicts['name'][rowcode])
            if rowcode in self.rowdict:
                #print('good in rowdict', self.pardicts['name'][rowcode])
                addrows[rowcode] = self.rowdict[rowcode]
            else:
                #print('no good in rowdict', self.pardicts['name'][rowcode])
                addrows[rowcode] = self.qtity + 2
                freshtoadd.append(rowcode)
                self.qtity += 1
        
        
        
            

##        print ('to be updated', addrows)
            

        #this one is at the end
        wb = openpyxl.load_workbook('FullPrice.xlsx')
        #wb = openpyxl.load_workbook('testprice.xlsx')
        ws = wb.get_sheet_by_name("Sheet1")
        #print('maxrow/column is', ws.max_row, ws.max_column)
##        print('wb opened')

        for code in addrows: #rows that are refreshed
            #print('updating good', self.pardicts['name'][code])
            ws.cell(row = addrows[code], column = 1).value = code
                
            for i in self.colnames[1:-1]:
                #print ('goods ',i,' is ',self.pardicts[i][code])
                
                if (code in self.pardicts[i]) and (self.pardicts[i][code] != None):                  

                    
                    ws.cell(row = addrows[code],
                            column = self.colnames.index(i)+1).value=\
                            self.pardicts[i][code]
                    
        for rowcode in self.zerofix:
            print('code is', rowcode)
            print('row is', self.rowdict[rowcode])

            fixedcode = '0'+rowcode
            ws.cell(row = self.rowdict[rowcode], column = 1).value = fixedcode

        


        try:
            wb.save('FullPrice.xlsx')
        except PermissionError:
            print("can't save wb")
            pass
        
##            print('spreadsheet open')
            #self.wbopenWarn.emit()
            ##send wbOpenWarn signal
            #QMessageBox.information(self, 'PermissionError', 'please close the spreadsheet')
##            print('msg displayed')
            
##        except Exception as e:
####            print("ExHandl started")
##            exc_type, exc_obj, exc_tb = sys.exc_info()
##            fname = os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
##            print(exc_type, fname, exc_tb.tb_lineno)
            
        self.unsynced = []
        print('spreadsheet synchronized')

        

        
        
                   
##        xlCodes = {}   
##        for i in range(2, ws.max_row+1):
##            xlCodes[ws.cell(row = i, column = 1).value] = i
##        addrow = ws.max_row+1
##
##        print ('xlCodes are', xlCodes)
##        
##        for barcode in self.barcodes: ##just change it to in self.unsynced
##
##            if barcode in xlCodes:
##                
##                i = xlCodes[barcode] ##refresh everything
##                ws.cell(row = i,
##                        column = self.colnames.index('amount')+1).value =\
##                        self.pardicts['amount'][barcode]               
##                
##                ws.cell(row = i,
##                        column = self.colnames.index('synctime')+1).value =\
##                        str(time.ctime())
##            
##            else:
##                
##                ws.cell(row = addrow, column = 1).value = barcode
##                
##                for i in self.colnames[1:-1]:
##                    
##                    print(i,' position adding in column',
##                          self.colnames.index(i)+1)                  
##                    
##                    ws.cell(row = addrow,
##                            column = self.colnames.index(i)+1).value=\
##                            self.pardicts[i][barcode]
##                    print(i,' position added, equals to',
##                          self.pardicts[i][barcode])
##                print('about to add synctime')                
##
##                ws.cell(row = addrow,
##                        column = self.colnames.index('synctime')+1).value =\
##                        str(time.ctime())
##                print('added synctime')
##                addrow += 1
##        
##        wb.save('testprice.xlsx')
        

if __name__ == '__main__':
    app = QApplication(sys.argv)
    ex = CentralWindow()
    sys.exit(app.exec_())

        
        
'''
        
    try: #yields KeyError
        price = self.worklist.pardicts['price'][code]
    except KeyError: #no such good in the spreadsheet 
        print ('Gave KeyError')
        self.openNewWindow()
        print ('opened window')

        
    ##learn to reproduce following stuff

    except Exception as e:
        print("ExHandl started")
        exc_type, exc_obj, exc_tb = sys.exc_info()
        fname = os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
        print(exc_type, fname, exc_tb.tb_lineno)
    '''
  
