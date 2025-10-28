import tkinter as tk
import sys
# sys.path.append("/userdata/Remote_Terminal/pymodbus_pkg")
# sys.path.append("/userdata/Remote_Terminal/pillow_pkg")
# sys.path.append("/userdata/Remote_Terminal/pyserial_pkg")
# sys.path.append("/userdata/Remote_Terminal/kivy_pkg")

from pymodbus.client.sync  import ModbusSerialClient 
from pymodbus.exceptions import ModbusException as exception
from tkinter import ttk,messagebox
from PIL import Image, ImageTk
import tkinter.font as tkfont
import struct ,os,sys
import serial.tools.list_ports
from datetime import datetime
import ctypes
import time
import threading
# import glob
now = datetime.now()
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except:
    pass
root = tk.Tk()
root.geometry("1280x800")  # Wider window for spacing
root.title("Remote Terminal")
bgcolor="#f5f5dc"
topbar="#444444"
maincolor="#999999"
textcolor="#000000"
# Configure root for resizing
root.grid_rowconfigure(1, weight=1)
root.grid_columnconfigure(0, weight=1)
cf = tkfont.Font(family="Comfortaa", size=8, weight="bold")
root.option_add("*Font", cf)
# --- Header Frame ---
header_frame = tk.Frame(root, bg=topbar, height=50)
header_frame.grid(row=0, column=0, sticky="ew")
header_frame.grid_propagate(False)
te=[]
re=[]
# Port, Slave ID, Address
connect=False
def open_connection_frame(event=None):
    global port_entry, baud_rate_var, parity_var, slave_id_entry, bytesize, stopbit,connection_frame,connected,ports
    if 'connection_frame' in globals() and connection_frame.winfo_exists():
        connection_frame.lift()  # Bring existing window to front
        return
    connection_frame = tk.Toplevel(root)
    connection_frame.title("Connection Setup")
    connection_frame.geometry("800x250")
    connection_frame.resizable(False, False)
    # --- Baud Rate (Radio Buttons) ---
    baud_rate_var = tk.StringVar(value="9600")
    baud_frame = tk.LabelFrame(connection_frame, text="Bard Rate")
    baud_frame.grid(row=0, column=0, padx=15, pady=10, sticky="n")
    baud_rates = ["4800","9600","14400","19200","28800","38400","57600","76800","115200"]
    for i, rate in enumerate(baud_rates):
        r = tk.Radiobutton(baud_frame, text=rate, variable=baud_rate_var, value=rate)
        r.grid(row=i % 3, column=i // 3, sticky="w", padx=5, pady=2)
    parity_var = tk.StringVar(value="N")
    parity_frame = tk.LabelFrame(connection_frame, text="Parity")
    parity_frame.grid(row=0, column=1, padx=15, pady=10, sticky="n")
    parities = [("None", "N"), ("Even", "E"), ("Odd", "O")]
    for i, (text, val) in enumerate(parities):
        r = tk.Radiobutton(parity_frame, text=text, variable=parity_var, value=val)
        r.pack(anchor="w", padx=5, pady=2)
    port_slave_frame = tk.Frame(connection_frame)
    port_slave_frame.grid(row=0, column=2, padx=15, pady=10, sticky="n")
    port_frame = tk.LabelFrame(port_slave_frame, text="PC Port")
    port_frame.pack(anchor="w", pady=(0, 10))
    # ports = glob.glob('/dev/ttyUSB*') + glob.glob('/dev/ttyS*') + glob.glob('/dev/ttyACM*')    
    ports = [port.device for port in serial.tools.list_ports.comports()]
    ports=list(ports)
    # print("Ports----",ports)
    port_entry = ttk.Combobox(port_frame, values=ports, state="normal", width=10)
    port_entry.current(0)
    print("Port---",port_entry)
    port_entry.pack(padx=5, pady=5)
    slave = tk.LabelFrame(port_slave_frame, text="Slave ID")
    slave.pack(anchor="w")
    slave_id_entry = ttk.Combobox(slave,values=[1,2,3,5,9,16],state="normal",width=10)
    slave_id_entry.set(1)
    slave_id_entry.pack(padx=5, pady=5)
    # bind all keys
    def key_handler(event):
        key = event.char
        # Baud rate shortcuts
        key_to_baud = {
            "1":"9600",
            "2": "14400",
            "3": "19200",
            "4": "38400",
            "0": "115200"
        }
        if key in key_to_baud:
            baud_rate_var.set(key_to_baud[key])
            print(f"Selected baud rate: {baud_rate_var.get()}")
        key_to_slave = {
             "1": 1,
             "5": 2,
             "6": 3,
             "7": 5,
             "8": 9,
             "0": 16,
         }
        if key in key_to_slave:
            slave_id_entry.set(key_to_slave[key])
            print(f"Selected Slave ID: {slave_id_entry.get()}")
    root.bind("<Key>", key_handler)
    bytesize_stopbit = tk.Frame(connection_frame)
    bytesize_stopbit.grid(row=0, column=3, padx=10, pady=10, sticky="n")
    byte_size = tk.LabelFrame(bytesize_stopbit, text="DataBits")
    byte_size.pack(anchor="w", pady=(0, 10))
    bytesize = ttk.Combobox(byte_size, values=["5", "6", "7", "8"], state="readonly", width=10)
    bytesize.current(3)
    bytesize.pack(padx=5, pady=5)
    stopbit_frame = tk.LabelFrame(bytesize_stopbit, text="StopBit")
    stopbit_frame.pack(anchor="w")
    stopbit = ttk.Combobox(stopbit_frame, values=["1", "2"], state="readonly", width=10)
    stopbit.current(0)
    stopbit.pack(padx=5, pady=5)
    # --- Connect Button Centered ---
    connect_button = tk.Button(connection_frame, text="Connect", width=10, height=2,command=connect_fun)
    connect_button.grid(row=1, column=0, columnspan=4, pady=10)
    connection_frame.grid_columnconfigure(0, weight=1)
    connection_frame.grid_columnconfigure(1, weight=1)
    connection_frame.grid_columnconfigure(2, weight=1)
    connection_frame.grid_columnconfigure(3, weight=1)



def resourse_path(relative_path):
    try:
        base_path=sys._MEIPASS
    except:
        base_path=os.path.abspath(".")
    return os.path.join(base_path,relative_path)
def on_key(event):
    # Print event info for debugging
    # print(event.keysym, event.state)
    if event.keysym == 'grave':
        open_connection_frame()

root.bind_all("<KeyPress>", on_key)

# file_img_path=resourse_path("/userdata/Remote_Terminal/images/settings.png")
file_img_path=resourse_path("images/settings.png")
file_img = Image.open(file_img_path)
file_img=file_img.resize((24,25))
file_icon = ImageTk.PhotoImage(file_img)
file_insert=tk.Label(header_frame,image=file_icon,cursor="hand2")
file_insert.image=file_icon
file_insert.grid(row=0,column=0,pady=5,padx=10)
file_insert.bind("<Button-1>",lambda e: open_connection_frame())
# logo_img=resourse_path("/userdata/Remote_Terminal/images/new_icon.png")
logo_img=resourse_path("images/new_icon.png")

output_path = "new_ico.ico"
# Delete if exists
if os.path.exists(output_path):
    os.remove(output_path)
connected=False
client=None
if connected==False:
    # dis_connect_img_path=resourse_path("/userdata/Remote_Terminal/images/Screenshot 2025-05-24 094416.png")
    dis_connect_img_path=resourse_path("images/Screenshot 2025-05-24 094416.png")
    dis_connect_img = Image.open(dis_connect_img_path)
    dis_connect_img=dis_connect_img.resize((25,25))
    dis_connect_icon = ImageTk.PhotoImage(dis_connect_img)
    dis_connect_insert=tk.Label(header_frame,image=dis_connect_icon,cursor="hand2")
    dis_connect_insert.image=dis_connect_icon
    dis_connect_insert.grid(row=0,column=2,pady=10,padx=10)
    dis_connect_insert.bind("<Button-1>",lambda e: showsetting())

def showsetting():
    messagebox.showinfo("Connection","click the setting and make connection")
# --- Main Content Area ---
main_frame = tk.Frame(root)
main_frame.grid(row=1, column=0, sticky="nsew")
main_frame.config(bg=maincolor)
main_frame.grid_rowconfigure(0, weight=1)
main_frame.grid_rowconfigure(1, weight=1)
main_frame.grid_columnconfigure(0, weight=1)
main_frame.grid_columnconfigure(1, weight=1)
def rgb(value):
    if len(value)!=3:
        messagebox.showwarning("color","the color is in RGBA format")
    return "#%02x%02x%02x" % value
#--------communication-------------
def calculate_crc(data: bytes) -> bytes:
    crc = 0xFFFF
    for b in data:
        crc ^= b
        for _ in range(8):
            if crc & 0x0001:
                crc = (crc >> 1) ^ 0xA001
            else:
                crc >>= 1
    return crc.to_bytes(2, byteorder='little')
formatted=""
def build_modbus_read_request(slave_id, function_code, address, quantity):
    global formatted
    frame = bytearray()
    formatted = now.strftime("%Y-%m-%d %H:%M:%S")
    frame.append(slave_id)
    frame.append(function_code)
    frame += address.to_bytes(2, byteorder='big')
    frame += quantity.to_bytes(2, byteorder='big')
    crc = calculate_crc(frame)
    frame += crc
    hex_frame = ' '.join(f'{byte:02X}' for byte in frame)
    print("Sending (Tx):", hex_frame)
    te.append(hex_frame)
    print("ttt-",formatted)
    return frame
def reconstruct_rx_frame(slave_id, function_code, registers):
    frame = bytearray()
    frame.append(slave_id)
    frame.append(function_code)
    byte_count = len(registers) * 2
    frame.append(byte_count)
    for reg in registers:
        frame += reg.to_bytes(2, byteorder='big')
    crc = calculate_crc(frame)
    frame += crc
    hex_frame = ' '.join(f'{b:02X}' for b in frame)
    print("Rx==",hex_frame)
    return hex_frame
def reconstruct_rx_frame_bits(slave_id, function_code, bits):
    frame = bytearray()
    frame.append(slave_id)
    frame.append(function_code)
    bit_data = bytearray()
    byte = 0
    for i, bit in enumerate(bits):
        if bit:
            byte |= (1 << (i % 8))
        if (i % 8 == 7) or (i == len(bits) - 1):
            bit_data.append(byte)
            byte = 0
    frame.append(len(bit_data))  # Byte count
    frame += bit_data
    crc = calculate_crc(frame)
    frame += crc
    hex_frame = ' '.join(f'{b:02X}' for b in frame)
    print("Rx (bits)==", hex_frame)
    return hex_frame
terminal_window=None
def terminal():
    global terminal_window,formatted
    if terminal_window is not None and terminal_window.winfo_exists():
        terminal_window.lift()
        return
    terminal_window = tk.Toplevel(root)
    terminal_window.title("Communication")
    terminal_window.geometry("600x400")
    canvas = tk.Canvas(terminal_window)
    scrollbar = tk.Scrollbar(terminal_window, orient="vertical", command=canvas.yview)
    canvas.configure(yscrollcommand=scrollbar.set)
    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")
    scrollable_frame = tk.Frame(canvas)
    canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
    scrollable_frame.bind(
        "<Configure>",
        lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
    )
    com_tit=tk.Label(scrollable_frame,text="--Frame--")
    com_tit.grid(row=0,column=0)
    time_tit=tk.Label(scrollable_frame,text="--Date & Time--")
    time_tit.grid(row=0,column=1)
    row = 1
    for i in range(len(te)):
        tx_label = tk.Label(scrollable_frame, text=f"Tx: {te[i]}", fg="blue", anchor='w', justify='left')
        tx_label.grid(row=row, column=0, sticky='w', padx=10)
        tk_time=tk.Label(scrollable_frame,text=formatted)
        tk_time.grid(row=row,column=1,sticky="w",padx=10)
        row += 1
        if i < len(re):
            rx_label = tk.Label(scrollable_frame, text=f"Rx: {re[i]}", fg="green", anchor='w', justify='left')
            rx_label.grid(row=row, column=0, sticky='w', padx=10)
            row += 1
#--------connect----------
show_text=""
show_out_text=""
show_dig_val=""
if connected==False:
    root.unbind_all("<Return>")
def connect_fun(event=None):
    global client, connected, selected_settings,show_text,show_out_text,show_dig_val,tot_poll,ports
    print(baud_rate_var.get(),port_entry.get(),slave_id_entry.get())
  
    try:
        if connected==True:
            root.unbind_all("<Return>")
        print("SELECTED--------",selected_board)
        selected_settings = {
            "port": port_entry.get(),
            "baudrate": int(baud_rate_var.get()),
            "parity": parity_var.get(),
            "slave_id": int(slave_id_entry.get()),
            "bytesize": int(bytesize.get()),
            "stopbits": int(stopbit.get())
        }
        # globals()["selected_settings"] = selected_settingss
        client = ModbusSerialClient(
            method='rtu',
            port=selected_settings["port"],
            baudrate=selected_settings["baudrate"],
            parity=selected_settings["parity"],
            bytesize=selected_settings["bytesize"],
            stopbits=selected_settings["stopbits"],
            timeout=1
        )
      
        if client.connect():
            connected = True
            if connected==True:
                root.unbind_all("<Return>")
            tot_poll=True
            if tot_poll==True:
                blub_insert.bind("<Button-1>",lambda e:star_poll())

            # connect_button.config(bg="lightblue")
            print("Connected to Modbus device")
            messagebox.showinfo("connect","connected successfully")
            print("Brfore",selected_settings)
        else:
            raise messagebox.showerror("Error response.","Check the connection")
            # print("Connection failed")
        
        if connected==True:
            root.unbind_all("<Return>")
            print("Connected Successfully")
            # connect_img_path=resourse_path("/userdata/Remote_Terminal/images/Screenshot 2025-05-24 094405.png")
            connect_img_path=resourse_path("images/Screenshot 2025-05-24 094405.png")
            connect_img = Image.open(connect_img_path)
            connect_img=connect_img.resize((25,25))
            connect_icon = ImageTk.PhotoImage(connect_img)
            connect_insert=tk.Label(header_frame,image=connect_icon,cursor="hand2")
            connect_insert.image=connect_icon
            connect_insert.grid(row=0,column=2,pady=10,padx=10)
            connect_insert.bind("<Button-1>",lambda e: disconnect())
            for r, rate in zip(radio_buttons, select_rates):
                if selected_board =="RT-M26" :
                    if rate!="RT-M26":
                        r.config(state="disabled")
                elif selected_board=="RT-M16":
                    if rate!="RT-M16":
                        r.config(state="disabled")
                elif selected_board=="RT-M14":
                    if rate!="RT-M14":
                        r.config(state="disabled")
                else:
                    if rate!="RT-D16":
                        r.config(state="disabled")
            #analog_connect_show--------
            all_regs=[]
            for l in range(2):
                # Read 2 registers (36+l, 36+l+1)
                device_result = client.read_holding_registers(0 + l, 1,unit=int(selected_settings["slave_id"]))
                print("ckecking",device_result)
                if selected_board=="RT-D16":
                    print("entered")
                    device_result = client.read_holding_registers(0 + l, 1,unit=int(selected_settings["slave_id"]))
                elif selected_board=="RT-M14":
                    print("selected-",selected_board)
                    device_result = client.read_holding_registers(18 + l, 1,unit=int(selected_settings["slave_id"]))
                    
                else:
                    device_result = client.read_holding_registers(36 + l, 1,unit=int(selected_settings["slave_id"]))
                if device_result.isError():
                    raise messagebox.showerror("Error response.","Check the Connection")
                print(device_result.registers)
                all_regs.extend(device_result.registers)
            if len(all_regs) == 2:
                high = all_regs[1]
                low = all_regs[0]
                combined = (high << 16) | low
                print(f"Combined 32-bit value: {combined}")
            if device_result and not device_result.isError():
                device_val.set(combined)
            else:
                print("Failed to read holding register")
            if selected_board=="RT-M26" or selected_board=="RT-M16":
                analog_show_address=0
                check_list=[]
                for j in range(8):
                    print("j",j)
                    enter_data=client.read_holding_registers(analog_show_address+j,1,unit=int(selected_settings["slave_id"]))
                    if enter_data.isError():
                        messagebox.showerror("Error response.","Check th econection")
                        break
                    build_modbus_read_request(selected_settings["slave_id"],3,analog_show_address+j,1)
                    if not enter_data.isError():
                        rx_hex = reconstruct_rx_frame(selected_settings["slave_id"], 3, enter_data.registers)
                        re.append(rx_hex)
                        print("Received (Rx):", rx_hex)
                    else:
                        re.append("Error")
                        print("Received (Rx): Error")
                    print(enter_data.registers)
                    if not enter_data.isError() and enter_data.registers:
                        val=enter_data.registers[0]
                        if val==0:
                            show_text="Voltage"
                            unit_label[j].config(text="V")
                            check_list.append(show_text)
                        elif val==1:
                            show_text="Current"
                            unit_label[j].config(text="mA")
                            check_list.append(show_text)
                        elif val==2:
                            show_text="Resistor"
                            unit_label[j].config(text="Ω")
                            check_list.append(show_text)
                        elif val==3:
                            show_text="NTC-10K"
                            unit_label[j].config(text="°C")
                            check_list.append(show_text)
                        elif val==4:
                            show_text="NTC-20K"
                            unit_label[j].config(text="°C")
                            check_list.append(show_text)
                        elif val==5:
                            show_text="PT-1000"
                            unit_label[j].config(text="°C")
                            check_list.append(show_text)
                        elif val==6:
                            show_text="Digital"
                            unit_label[j].config(text="D")
                            check_list.append(show_text)
                        else:
                            show_text=""
                        combobox[j].set(show_text)
                print("check-list",check_list)
                Address=8
                for n in range(8):
                    print("n",8+n*2)
                    result = client.read_holding_registers(Address+n * 2, 2,unit=int(selected_settings["slave_id"]))
                    build_modbus_read_request(selected_settings["slave_id"],3,Address+n*2,2)
                    if not result.isError():
                        rx_hex = reconstruct_rx_frame(selected_settings["slave_id"], 3, result.registers)
                        re.append(rx_hex)
                        print("Received (Rx):", rx_hex)
                    else:
                        re.append("Error")
                        print("Received (Rx): Error")
                    print(result.registers)
                    print(result.registers)
                    if result.isError():
                        print(f"Error reading input {n+1}")
                        continue
                    float_value = regs_to_float(result.registers, "ABCD")
                    # value_label[i].config(text=f"{float_value:.2f}")
                    float_digit=round(float_value,2)
                    print("float_digit",float_digit)
                    check_data=check_list[n]
                    print("check-list[n]",check_data)
                    if check_data in ["Voltage","Current","Resistor","NTC-10K","NTC-20K","PT-1000"]:
                        print("normal")
                        value_label[n].config(text=f"{float_value:.2f}")
                    elif check_data == "Digital" and float(float_digit)==0.0:
                        print("Digi=Low")
                        value_label[n].config(text="Low")
                    elif check_data == "Digital" and float(float_digit)==1.0:
                        print("digit-high=High")
                        value_label[n].config(text="High")
                #--------analog-Output----------------
                for k in range(4):
                    result_out=client.read_holding_registers(24+k,1,unit=int(selected_settings["slave_id"]))
                    build_modbus_read_request(selected_settings["slave_id"],3,24+k,1)
                    if not result_out.isError():
                        rx_hex = reconstruct_rx_frame(selected_settings["slave_id"], 3, result_out.registers)
                        re.append(rx_hex)
                        print("Received (Rx):", rx_hex)
                    else:
                        re.append("Error")
                        print("Received (Rx): Error")
                    print(result_out.registers)
                    # print("val_out",val_out)
                    if not result_out.isError() and result_out.registers:
                        val_out=result_out.registers[0]
                        if val_out == 0:
                            show_out_text = "Voltage"
                            unit_label_out[k].config(text="V")
                            current_value = value_entry_out[k].get().strip()  # get current text
                            if current_value != "2.0":
                                value_entry_out[k].delete(0, tk.END)
                                value_entry_out[k].insert(0, "2.0")
                            else:
                                value_entry_out[k].delete(0, tk.END)
                                value_entry_out[k].insert(0, "2.0")  # if already 2.0, clear it
                        elif val_out==1:
                            show_out_text="Current"
                            unit_label_out[k].config(text="mA")
                            value_entry_out[k].insert(0, "4.0")
                        else:
                            show_out_text=""
                        print(show_out_text)
                        combobox_out[k].set(show_out_text)
                    else:
                        print("not analog_In")
            #---Digital_input and Digital_output ------------------------
                if selected_board=="RT-M26":
                    digital_input_pooling()
                if selected_board =="RT-M26":
                    for r in range(6):
                        print("---------r", r)
                        result_out_coil = client.read_coils(r, 1, unit=int(selected_settings["slave_id"]))
                        build_modbus_read_request(selected_settings["slave_id"], 1, r, 1)
                        if result_out_coil and not result_out_coil.isError() and result_out_coil.bits:
                            print(result_out_coil.bits)
                            val_dig_out = result_out_coil.bits[0] 
                            print("Digital bit:", val_dig_out)
                            if val_dig_out is False:
                                show_dig_val = "Low"
                            elif val_dig_out is True:
                                show_dig_val = "High"
                            else:
                                show_dig_val = "Error"
                            digital_out_value[r].set(show_dig_val)
                        else:
                            print(f"⚠️ Error or no data in result_out_coil.bits for RT-M26 output {r}")
                if selected_board=="RT-M16":
                    for r in range(4):
                        print("-----------RT-M16")
                        print("r",r)
                        result_out_coil=client.read_coils(0+r,1,unit=int(selected_settings["slave_id"]))
                        build_modbus_read_request(selected_settings["slave_id"],1,0+r,1)
                        if not result_out_coil.isError():
                            rx_hex = reconstruct_rx_frame_bits(selected_settings["slave_id"], 1, result_out_coil.bits)
                            re.append(rx_hex)
                            print("Received (Rx):", rx_hex)
                        else:
                            re.append("Error")
                            print("Received (Rx): Error")
                        print(result_out_coil.bits)
                        print(result_out_coil.bits[0])
                        if not result_out_coil.isError() and result_out_coil.bits:
                            val_dig_out=result_out_coil.bits[0]
                            if val_dig_out==False:
                                show_dig_val="Low"
                            elif val_dig_out==True:
                                show_dig_val="High"
                            else:
                                show_dig_val="Error"
                            digital_out_value_RT_M16[r].set(show_dig_val)
                        else:
                            print("digital_output_not connected")
            elif selected_board=="RT-D16":
                root.bind("<Key>", key_high, add="+")
                digital_in_D16()
                for r in range(4):
                    print("r",r)
                    result_out_coil=client.read_coils(0+r,1,unit=int(selected_settings["slave_id"]))
                    build_modbus_read_request(selected_settings["slave_id"],1,0+r,1)
                    if not result_out_coil.isError():
                        rx_hex = reconstruct_rx_frame_bits(selected_settings["slave_id"], 1, result_out_coil.bits)
                        re.append(rx_hex)
                        print("Received (Rx):", rx_hex)
                    else:
                        re.append("Error")
                        print("Received (Rx): Error")
                    print(result_out_coil.bits)
                    print(result_out_coil.bits[0])
                    if not result_out_coil.isError() and result_out_coil.bits:
                        val_dig_out=result_out_coil.bits[0]
                        if val_dig_out==False:
                            show_dig_val="Low"
                        elif val_dig_out==True:
                            show_dig_val="High"
                        else:
                            show_dig_val=""
                        digital_out_D16[r].set(show_dig_val)
                    else:
                        print("digital_output_not connected")
            elif selected_board=="RT-M14":
                    root.bind("<Key>", key_high, add="+")
                    analog_show_address=0
                    check_list=[]
                    for j in range(4):
                        print("j",j)
                        enter_data=client.read_holding_registers(analog_show_address+j,1,unit=int(selected_settings["slave_id"]))
                        if enter_data.isError():
                            messagebox.showerror("Error response.","Check th econection")
                            break
                        build_modbus_read_request(selected_settings["slave_id"],3,analog_show_address+j,1)
                        if not enter_data.isError():
                            rx_hex = reconstruct_rx_frame(selected_settings["slave_id"], 3, enter_data.registers)
                            re.append(rx_hex)
                            print("Received (Rx):", rx_hex)
                        else:
                            re.append("Error")
                            print("Received (Rx): Error")
                        print(enter_data.registers)
                        if not enter_data.isError() and enter_data.registers:
                            val=enter_data.registers[0]
                            if val==0:
                                show_text="Voltage"
                                unit_label[j].config(text="V")
                                check_list.append(show_text)
                            elif val==1:
                                show_text="Current"
                                unit_label[j].config(text="mA")
                                check_list.append(show_text)
                            elif val==2:
                                show_text="Resistor"
                                unit_label[j].config(text="Ω")
                                check_list.append(show_text)
                            elif val==3:
                                show_text="NTC-10K"
                                unit_label[j].config(text="°C")
                                check_list.append(show_text)
                            elif val==4:
                                show_text="NTC-20K"
                                unit_label[j].config(text="°C")
                                check_list.append(show_text)
                            elif val==5:
                                show_text="PT-1000"
                                unit_label[j].config(text="°C")
                                check_list.append(show_text)
                            elif val==6:
                                show_text="Digital"
                                unit_label[j].config(text="D")
                                check_list.append(show_text)
                            else:
                                show_text=""
                            combobox[j].set(show_text)
                    print("check-list",check_list)
                    Address=4
                    for n in range(4):
                        print("n",8+n*2)
                        result = client.read_holding_registers(Address+n * 2, 2,unit=int(selected_settings["slave_id"]))
                        build_modbus_read_request(selected_settings["slave_id"],3,Address+n*2,2)
                        if not result.isError():
                            rx_hex = reconstruct_rx_frame(selected_settings["slave_id"], 3, result.registers)
                            re.append(rx_hex)
                            print("Received (Rx):", rx_hex)
                        else:
                            re.append("Error")
                            print("Received (Rx): Error")
                        print(result.registers)
                        print(result.registers)
                        if result.isError():
                            print(f"Error reading input {n+1}")
                            continue
                        float_value = regs_to_float(result.registers, "ABCD")
                        # value_label[i].config(text=f"{float_value:.2f}")
                        float_digit=round(float_value,2)
                        print("float_digit",float_digit)
                        check_data=check_list[n]
                        print("check-list[n]",check_data)
                        if check_data in ["Voltage","Current","Resistor","NTC-10K","NTC-20K","PT-1000"]:
                            print("normal")
                            value_label[n].config(text=f"{float_value:.2f}")
                        elif check_data == "Digital" and float(float_digit)==0.0:
                            print("Digi=Low")
                            value_label[n].config(text="Low")
                        elif check_data == "Digital" and float(float_digit)==1.0:
                            print("digit-high=High")
                            value_label[n].config(text="High")
                    for r in range(4):
                        print("---------r", r)
                        result_out_coil = client.read_coils(0+r, 1, unit=int(selected_settings["slave_id"]))
                        build_modbus_read_request(selected_settings["slave_id"], 1,0, 1)
                        if result_out_coil and not result_out_coil.isError() and result_out_coil.bits:
                            print(result_out_coil.bits)
                            val_dig_out = result_out_coil.bits[0] 
                            print("Digital bit:", val_dig_out)
                            if val_dig_out is False:
                                show_dig_val = "Low"
                            elif val_dig_out is True:
                                show_dig_val = "High"
                            else:
                                show_dig_val = "Error"
                            digital_out_M14[r].set(show_dig_val)
                        else:
                            print(f"⚠️ Error or no data in result_out_coil.bits for RT-M26 output {r}")
                        digital_input_RT_M14_pooling()
                    #--------analog-Output----------------
                    for k in range(2):
                        result_out=client.read_holding_registers(12+k,1,unit=int(selected_settings["slave_id"]))
                        print("---RT_M14---",result_out)
                        build_modbus_read_request(selected_settings["slave_id"],3,11+k,1)
                        if not result_out.isError():
                            rx_hex = reconstruct_rx_frame(selected_settings["slave_id"], 3, result_out.registers)
                            re.append(rx_hex)
                            print("Received (Rx):", rx_hex)
                        else:
                            re.append("Error")
                            print("Received (Rx): Error")
                        print(result_out.registers)
                        # print("val_out",val_out)
                        if not result_out.isError() and result_out.registers:
                            val_out=result_out.registers[0]
                            if val_out==0:
                                show_out_text="Voltage"
                                unit_label_out[k].config(text="V")
                                if val_out == 0:
                                    show_out_text = "Voltage"
                                    unit_label_out[k].config(text="V")
                                    current_value = value_entry_out[k].get().strip()  # get current text
                                    if current_value != "2.0":
                                        value_entry_out[k].delete(0, tk.END)
                                        value_entry_out[k].insert(0, "2.0")
                                    else:
                                        value_entry_out[k].delete(0, tk.END)
                                        value_entry_out[k].insert(0, "2.0")
                            elif val_out==1:
                                show_out_text="Current"
                                unit_label_out[k].config(text="mA")
                                value_entry_out[k].insert(0, "4.0")
                            else:
                                show_out_text=""
                            print(show_out_text)
                            combobox_out[k].set(show_out_text)
                        else:
                            print("not analog_In")
            else:
                pass
    except Exception as e:
        print(f"Error connecting: {e}")
        pass        
RT_D16=False
if  connected==False:
    root.bind_all("<Return>", connect_fun, add="+")
#-------analog input-------
unit_map = {
        " ":" ",
        "Voltage": "V",
        "Current": "mA",
        "Resistor": "Ω",
        "NTC-20K": "°C",
        "NTC-10K": "°C",
        "PT-1000": "°C",
        "Digital":"D"
    }

combo_boxes = []  # global list accessible to both key_press and create_analog_input_frame
def key_press(event=None):
    key_to_cb = {
        "q": "Voltage",
        "w": "Digital",

    }
    key = event.char.lower()
    if key in key_to_cb:
        new_value = key_to_cb[key]
        # Apply the new value to all comboboxes
        for i, cb in enumerate(combo_boxes):
            cb.set(new_value)
            # Update corresponding unit label if it exists
            if i < len(unit_label):
                unit_label[i].config(text=unit_map.get(new_value, "°C"))
def create_analog_input_frame(main_frame,count=8):
    global analog_input, combobox, value_label, unit_label, unit_map,  read_button
    analog_input = tk.Frame(main_frame,  borderwidth=1, relief="sunken")
    analog_input.grid(row=0, column=0, sticky="nsew", padx=10, pady=5)
    analog_input.config(bg=rgb((245, 245, 220)))
    for col in range(4):
        analog_input.grid_columnconfigure(col, weight=1)
# Variables
    combobox = []
    value_label = []
    unit_label = []
    def update_label(index):
        selected_type = combobox[index].get()
        unit_label[index].config(text=unit_map.get(selected_type, "°C"))
# print("show_text",show_text)
    for i in range(count):
        row = i + 1
        tk.Label(analog_input, text=f"Analog IN-{i+1}",bg=rgb((245, 245, 220))).grid(row=row, column=0, padx=5, pady=5, sticky="w")
        cb = ttk.Combobox(
            analog_input,
            values=["Voltage", "Current", "Resistor", "NTC-10K", "NTC-20K", "PT-1000","Digital"],
            state="readonly",
            width=10
        )
        combo_boxes.append(cb)
        # cb.set("Voltage")
        cb.grid(row=row, column=1, padx=5, pady=5)
        cb.bind("<<ComboboxSelected>>", lambda event, idx=i: update_label(idx))
        combobox.append(cb)
        vl = tk.Label(analog_input, text="0.00", width=10, anchor="e",bg="lightgrey")
        vl.grid(row=row, column=2, padx=5, pady=5)
        value_label.append(vl)
        ul = tk.Label(analog_input, text=unit_map[" "],bg=rgb((245, 245, 220)))
        ul.grid(row=row, column=3, padx=5, pady=5)
        unit_label.append(ul)
        if count==4:
            read_button = tk.Button(analog_input, text="Read", width=10, command=lambda: poll_analog_inputs_RT_M14())
            read_button.grid(row=5, column=2, pady=10)
        else:
            read_button = tk.Button(analog_input, text="Read", width=10, command=lambda:poll_analog_inputs())
            read_button.grid(row=9, column=2, pady=10)
root.bind_all("<Key>", key_press, add="+")
def regs_to_float(a, b="ABCD"):
    a1, a2 = a
    x1 = a1.to_bytes(2, byteorder="big")
    x2 = a2.to_bytes(2, byteorder="big")
    if b == "ABCD":
        r = x1 + x2
    elif b == "DCBA":
        r = x2[::-1] + x1[::-1]
    elif b == "BADC":
        r = x1[::-1] + x2[::-1]
    else:
        raise ValueError(f"Unsupported byte order: {b}")
    print("r",r)
    return struct.unpack(">f", r)[0]
# Poll function
selected=[]
def poll_analog_inputs():
    try:
        slave_id = int( selected_settings["slave_id"])
        print(slave_id)
        analog_start_address = 8
        write_address = 0
        for i in range(8):
            selected_type = combobox[i].get()
            selected.append(selected_type)
            value_add = {
                "Voltage": 0,
                "Current": 1,
                "Resistor": 2,
                "NTC-10K": 3,
                "NTC-20K": 4,
                "PT-1000": 5,
                "Digital":6,
            }.get(selected_type, None)
            if value_add is None:
                print("Unknown type selected")
                continue
            client.write_register(write_address + i, value_add,unit=slave_id)
            unit_label[i].config(text=unit_map.get(selected_type, ""))
        for i in range(8):
            print("i",i)
            print("i*2",i+analog_start_address+i*2)
            result = client.read_holding_registers(analog_start_address + i * 2, 2,unit=slave_id)
            if result.isError():
                    messagebox.showerror("Error response.","Check the Connection")
                    break
            build_modbus_read_request(selected_settings["slave_id"],3,analog_start_address+i*2,2)
            if not result.isError():
                rx_hex = reconstruct_rx_frame(selected_settings["slave_id"], 3, result.registers)
                re.append(rx_hex)
            else:
                re.append("Error")
            print(result.registers)
            if result.isError():
                print(f"Error reading input {i+1}")
                continue
            float_value = regs_to_float(result.registers, "ABCD")
            # value_label[i].config(text=f"{float_value:.2f}")
            float_digit=round(float_value,2)
            print("float-fun",regs_to_float)
            print("float-value",float_digit)
            selected1_type=selected[i]
            print("Selected_type-out",selected1_type)
            if selected1_type=="Digital" and float(float_digit)==0.0:
                print("Selected_type-in",selected_type)
                print("digit-low")
                value_label[i].config(text="Low")
            elif selected1_type=="Digital" and float(float_digit)==1.0:
                print("digit-high")
                value_label[i].config(text="High")
            else:
                print("normal")
                value_label[i].config(text=f"{float_value:.2f}")
    except Exception as e:
        print("Error in polling:", e)
def safe_config(widget, **kwargs):
    """Safely configure a widget only if it still exists"""
    try:
        if widget and widget.winfo_exists():
            widget.config(**kwargs)
    except Exception:
        pass

def poll_analog_inputs_RT_M14():
    try:
        slave_id = int( selected_settings["slave_id"])
        print(slave_id)
        analog_start_address = 4
        write_address = 0
        for i in range(4):
            selected_type = combobox[i].get()
            selected.append(selected_type)
            value_add = {
                "Voltage": 0,
                "Current": 1,
                "Resistor": 2,
                "NTC-10K": 3,
                "NTC-20K": 4,
                "PT-1000": 5,
                "Digital":6,
            }.get(selected_type, None)
            if value_add is None:
                print("Unknown type selected")
                continue
            client.write_register(write_address + i, value_add,unit=slave_id)
            unit_label[i].config(text=unit_map.get(selected_type, ""))
        for i in range(4):
            print("i",i)
            print("i*2",i+analog_start_address+i*2)
            result = client.read_holding_registers(analog_start_address + i * 2, 2,unit=slave_id)
            if result.isError():
                    messagebox.showerror("Error response.","Check the Connection")
                    break
            build_modbus_read_request(selected_settings["slave_id"],3,analog_start_address+i*2,2)
            if not result.isError():
                rx_hex = reconstruct_rx_frame(selected_settings["slave_id"], 3, result.registers)
                re.append(rx_hex)
            else:
                re.append("Error")
            print(result.registers)
            if result.isError():
                print(f"Error reading input {i+1}")
                continue
            float_value = regs_to_float(result.registers, "ABCD")
            # value_label[i].config(text=f"{float_value:.2f}")
            float_digit=round(float_value,2)
            print("float-fun",regs_to_float)
            print("float-value",float_digit)
            selected1_type=selected[i]
            print("Selected_type-out",selected1_type)
            if selected1_type=="Digital" and float(float_digit)==0.0:
                print("Selected_type-in",selected_type)
                print("digit-low")
                value_label[i].config(text="Low")
            elif selected1_type=="Digital" and float(float_digit)==1.0:
                print("digit-high")
                value_label[i].config(text="High")
            else:
                print("normal")
                value_label[i].config(text=f"{float_value:.2f}")
    except Exception as e:
        print("Error in polling:", e)
# # --- Analog Outputs ---
click_value = []  # store list of entry widgets

def key_v_m(event=None):
    key_to_cb = {
        "v": [2.5, 3.5, 4.5, 5.5],
        "b": [2.0, 3.0, 4.0, 5.0],
        "n": [5.0, 5.0, 3.0, 2.0],
    }
    key = event.char.lower()

    if key in key_to_cb:
        new_values = key_to_cb[key]

        # Apply new values to all entries
        for i, entry in enumerate(click_value):
            entry.delete(0, tk.END)
            if i < len(new_values):
                entry.insert(0, str(new_values[i]))
        print(f"Set values to {new_values}")

def create_analog_output_frame(main_frame, count=4):
    print("Count---------",count)
    global analog_output, combobox_out, unit_label_out, value_entry_out,limits, unit_map, aout_btn, vl
    analog_output = tk.Frame(main_frame,borderwidth="1",relief="sunken")
    analog_output.grid(row=0, column=1, sticky="nsew",padx=10,pady=5)
    analog_output.config(bg=rgb((245, 245, 220)))
    analog_output.grid_columnconfigure(0, weight=1)
    analog_output.grid_columnconfigure(1, weight=1)
    analog_output.grid_columnconfigure(2, weight=1)
    analog_output.grid_columnconfigure(3, weight=1)
    combobox_out=[]
    unit_label_out=[]
    value_entry_out=[]
    limits = {
        "Voltage": (1.5, 8.0),
        "Current": (4.0, 20.0),
    }
    click_value.clear()
    for i in range(count):
        tk.Label(
            analog_output, text=f"Analog OUT-{i+1}",
            bg=rgb((245, 245, 220))
        ).grid(row=i, column=0, padx=5, pady=5, sticky="w")
        cb_out = ttk.Combobox(
            analog_output,
            values=["Voltage", "Current"],
            state="readonly", width=10
        )
        cb_out.grid(row=i, column=1, padx=5, pady=5)
        cb_out.bind("<<ComboboxSelected>>", lambda event, idx=i: update_unit_label(idx))
        combobox_out.append(cb_out)
        vl = tk.Entry(analog_output, width=7, justify="right", bg="white")
        vl.grid(row=i, column=2, padx=5, pady=5)
        value_entry_out.append(vl)
        click_value.append(vl) 
        def inc(entry=vl, combobox=cb_out):
            try:
                value = float(entry.get())
            except ValueError:
                value = 0.0  
            value += 0.5
            entry.delete(0, tk.END)
            selected_mode = combobox.get()
            if selected_mode == "Voltage":
                if 1.5 < value < 8.5:
                    entry.insert(0, f"{value:.1f}")
                else:
                    entry.insert(0, "2.0")  
            elif selected_mode == "Current":
                if 4.0 < value < 20.5:
                    entry.insert(0, f"{value:.1f}")
                else:
                    entry.insert(0, "4.0")  
            else:
                entry.insert(0, "0.0")
        def dec(entry=vl, combobox=cb_out):
            try:
                value = float(entry.get())
            except ValueError:
                value = 0.0
            value -= 0.5
            selected_mode = combobox.get()
            if selected_mode == "Voltage":
                if 1.5 < value < 8.5:
                    entry.delete(0, tk.END)
                    entry.insert(0, f"{value:.1f}")
                elif value <= 1.5:
                    pass  # Do nothing if below lower limit
                else:
                    entry.delete(0, tk.END)
                    entry.insert(0, "2.0")  # Reset on overflow
            elif selected_mode == "Current":
                if 4.0 < value < 20.5:
                    entry.delete(0, tk.END)
                    entry.insert(0, f"{value:.1f}")
                else:
                    entry.delete(0, tk.END)
                    entry.insert(0, "4.0")
        button_frame = tk.Frame(analog_output, bg=rgb((245, 245, 220)))
        button_frame.grid(row=i, column=3, padx=5, pady=5)
        arr = tk.Button(button_frame, text="\u2191", width=2, command=inc)
        arr.pack(side="left", padx=1)
        ar_do = tk.Button(button_frame, text="\u2193", width=2, command=dec)
        ar_do.pack(side="left", padx=1)
        ul = tk.Label(analog_output, text=unit_map[" "], bg=rgb((245, 245, 220)))
        ul.grid(row=i, column=4, padx=5, pady=5)
        unit_label_out.append(ul)
        if count==2:
           aout_btn=tk.Button(analog_output,text="Write",width=10,command=analog_output_RT_M14_polling)
           aout_btn.grid(row=5,column=2,pady=10)
        else:  
            aout_btn=tk.Button(analog_output,text="Write",width=10,command=analog_output_polling)
            aout_btn.grid(row=9,column=2,pady=10)
root.bind_all("<Key>",key_v_m, add="+")
def update_unit_label(idx):
    selected_value = combobox_out[idx].get()
    unit_label_out[idx].config(text=unit_map.get(selected_value, ""))
    if selected_value == "Current":
        value_entry_out[idx].delete(0, tk.END)
        value_entry_out[idx].insert(0, "4.0")
    elif selected_value == "Voltage":
        value_entry_out[idx].delete(0, tk.END)
        value_entry_out[idx].insert(0, "2.0")
    else:
        value_entry_out[idx].delete(0, tk.END)
        value_entry_out[idx].insert(0, "0.0")

def float_to_regs(value):
    byte_data = struct.pack('>f', value)
    reg1 = int.from_bytes(byte_data[0:2], byteorder="big", signed=False)
    reg2 = int.from_bytes(byte_data[2:4], byteorder="big", signed=False)
    print(f"Reg1: {reg1} (0x{reg1:04X})")
    print(f"Reg2: {reg2} (0x{reg2:04X})")
    return [reg1, reg2]
def validate_value(value, output_type):
    min_val, max_val = limits[output_type]
    # vl.config(bg="red")
    return min_val <= value <= max_val
def analog_output_polling():
    try:
        print("clicked Ananlog_output")
        slave_id = int( selected_settings["slave_id"])
        for i in range(4):
            try:
                select_type_out = combobox_out[i].get()
                value_str = value_entry_out[i].get()
                try:
                    value_label_out = float(value_str)
                except ValueError:
                    print(f"Invalid value for Output {i+1}: {value_str}")
                    continue
                if not validate_value(value_label_out, select_type_out):
                    min_val, max_val = limits[select_type_out]
                    print(f"Output {i+1}: Value {value_label_out} out of range ({min_val}-{max_val})")
                    continue
                registers = float_to_regs(value_label_out)
                # print("registers",registers)
                config_address = 24+i
                config_value = 0 if select_type_out == "Voltage" else 1
                print("Value",config_value)
                print("Address",config_address+i)
                config_result = client.write_registers(config_address, config_value,unit=slave_id)
                if config_result.isError():
                    messagebox.showerror("Error response.","Check th econection")
                    break
                data_address = 28
                write_result = client.write_registers(data_address+i*2, registers, unit=slave_id)
                print(data_address+i*2)
            except Exception as e:
                print(f"Error processing Output {i+1}: {e}")
    except Exception as e:
        print(f"Error in digital_polling: {e}")

def analog_output_RT_M14_polling():
    try:
        slave_id = int( selected_settings["slave_id"])
        for i in range(2):
            try:
                select_type_out = combobox_out[i].get()
                value_str = value_entry_out[i].get()
                try:
                    value_label_out = float(value_str)
                except ValueError:
                    print(f"Invalid value for Output {i+1}: {value_str}")
                    continue
                if not validate_value(value_label_out, select_type_out):
                    min_val, max_val = limits[select_type_out]
                    print(f"Output {i+1}: Value {value_label_out} out of range ({min_val}-{max_val})")
                    continue
                registers = float_to_regs(value_label_out)
                # print("registers",registers)
                config_address = 12+i
                config_value = 0 if select_type_out == "Voltage" else 1
                print("Value",config_value)
                print("Address",config_address+i)
                config_result = client.write_registers(config_address, config_value,unit=slave_id)
                if config_result.isError():
                    messagebox.showerror("Error response.","Check th econection")
                    break
                data_address = 14
                write_result = client.write_registers(data_address+i*2, registers, unit=slave_id)
                print(data_address+i*2)
            except Exception as e:
                print(f"Error processing Output {i+1}: {e}")
    except Exception as e:
        print(f"Error in digital_polling: {e}")

# --- Digital Inputs (placeholder only) ---
digital_out_value = []  # list of comboboxes
def key_high(event=None):
    key_to_cb = {
        "a": "High",
        "s": "Low"
    }
    key = event.char.lower()
    if key in key_to_cb:
        new_value = key_to_cb[key]
        # Apply new value to all comboboxes
        for com in digital_out_value:
            com.set(new_value)
        print(f"Set all outputs to: {new_value}")
def RT_M26_frame():
    create_analog_output_frame(main_frame,count=4)
    create_analog_input_frame(main_frame,count=8)
    global digital_input_labels,  digital_input,digital_input_labels, btn_d_in, digital_output,  btn_dout
    digital_input = tk.Frame(main_frame,borderwidth="1",relief="sunken",bg="red")
    digital_input.grid(row=1, column=0, sticky="nsew",padx=10,pady=5)
    digital_input.config(bg=rgb((245, 245, 220)))
    digital_input.grid_columnconfigure(0, weight=1)
    digital_input.grid_columnconfigure(1, weight=1)
    digital_input.grid_columnconfigure(2, weight=1)
    digital_input.grid_columnconfigure(3, weight=1)
    digital_input_labels=[]
    for i in range(8):
        tk.Label(digital_input, text=f"Digital IN - {i+1}",bg=rgb((245, 245, 220))).grid(row=i, column=0, padx=5,sticky="w")
        state_label = tk.Label(digital_input, text=" ", width=10, anchor="w",bg="lightgrey")
        state_label.grid(row=i, column=1, padx=5, pady=5)
        digital_input_labels.append(state_label)
        btn_dout=tk.Button(digital_input,text="Read",width=10,command=digital_input_pooling)
        btn_dout.grid(row=9,column=1,pady=5)
# # --- Digital Outputs ---
    digital_output = tk.Frame(main_frame,borderwidth="1",relief="sunken")
    digital_output.grid(row=1, column=1, sticky="nsew",padx=10,pady=5)
    digital_output.config(bg=rgb((245, 245, 220)))
    digital_output.grid_columnconfigure(0, weight=1)
    digital_output.grid_columnconfigure(1, weight=1)
    digital_output.grid_columnconfigure(2, weight=1)
    digital_output.grid_columnconfigure(3, weight=1)
    for i in range(6):
        tk.Label(digital_output, text=f"Digital OUT - {i+1}",bg=rgb((245, 245, 220))).grid(row=i, column=0, padx=5, pady=5,sticky="w")
        com=ttk.Combobox(digital_output,values=("High","Low"),state="readonly",width=10)
        # com.set("Low")
        
        com.grid(row=i,column=1,padx=5,pady=5)
        digital_out_value.append(com)
        btn_d_in=tk.Button(digital_output,text="Write",width=10,command=digital_output_pooling)
        btn_d_in.grid(row=7,column=1,pady=10)

            # Update corresponding unit label if it exists
root.bind_all("<Key>", key_high, add="+")
#--------------RT-M14--Digital_input_pooling----------------
def digital_input_RT_M14_pooling():
    global digital_input_M14
    slave_id = int(selected_settings["slave_id"])
    digital_address = 4  # starting address
    digital_input_M14=[]
    for i in range(4):
        try:
            result = client.read_coils(digital_address + i, 1,unit=slave_id)
            # if result.isError():
            #     raise messagebox.showerror("Error response.","Check th econection")
            build_modbus_read_request(selected_settings["slave_id"],1,digital_address+i,i)
            if not result.isError():
                rx_hex = reconstruct_rx_frame_bits(selected_settings["slave_id"], 1, result.bits)
                re.append(rx_hex)
                print("Received (Rx):", rx_hex)
            else:
                re.append("Error")
                print("Received (Rx): Error")
            if result.isError():
                # messagebox.showerror("Error response.","Check th econection")
                break
            # Get the first (and only) bit
            bit_value = result.bits[0]
            value = "High" if bit_value else "Low"
            print("value",value)
            dig_input_M14[i].config(text=value)
            
        except Exception as e:
            print(f"Exception at coil {digital_address + i}: {e}")
            digital_input_M14[i].config(text="Error")
def digital_input_pooling():
    global  digital_input_labels
    slave_id = int(selected_settings["slave_id"])
    digital_address = 6  # starting address
    for i in range(8):
        try:
            result = client.read_coils(digital_address + i, 1,unit=slave_id)
            # if result.isError():
            #     raise messagebox.showerror("Error response.","Check th econection")
            build_modbus_read_request(selected_settings["slave_id"],1,digital_address+i,i)
            if not result.isError():
                rx_hex = reconstruct_rx_frame_bits(selected_settings["slave_id"], 1, result.bits)
                re.append(rx_hex)
                print("Received (Rx):", rx_hex)
            else:
                re.append("Error")
                print("Received (Rx): Error")
            if result.isError():
                messagebox.showerror("Error response.","Check th econection")
                break
            # Get the first (and only) bit
            bit_value = result.bits[0]
            value = "High" if bit_value else "Low"
            print("value",value)
            digital_input_labels[i].config(text=value)
        except Exception as e:
            print(f"Exception at coil {digital_address + i}: {e}")
            digital_input_labels[i].config(text="Error")
def digital_output_pooling():
    for i in range(6):
        slave_ID=int(selected_settings["slave_id"])
        digital_out_address=0
        selected_value = digital_out_value[i].get()
        values = True if selected_value == "High" else False
        result=client.write_coil(digital_out_address+i,values,unit=slave_ID)
        if result.isError():
            messagebox.showerror("Error response.","Check th econection")
            break
            
RT_M26_frame()
digital_out_value_RT_M16=[]
# 3433557
#polling_____________________________________
def prepare_polling_settings():
    global  digital_input_labels
    combobox_values = []
    if selected_board == "RT-M16":
        digital_out_RT_M16 = []
        for i in range(4):
            try:
                digital_out_st = digital_out_value_RT_M16[i].get()
            except Exception as e:
                print(f"Error reading digital_out_RT_M16[{i}]:", e)
                digital_out_st = ""
            digital_out_RT_M16.append(digital_out_st)
        return {
            "combobox_values": combobox_values,
            # "analog_out": analog_out_values,
            "digital_RT_M16": digital_out_RT_M16,
        }
    elif selected_board=="RT-D16":
        digital_out_val_D16 = []
        for i in range(4):
            digital_out_st = digital_out_D16[i].get()
            digital_out_val_D16.append(digital_out_st)
        digital_in_val_D16=[]
        for i in range(12):
            digital_in= dig_input_D16[i]
            digital_in_val_D16.append(digital_in)
        return {
        "digital_o_D16": digital_out_val_D16,
        "digital_i_D16":digital_in_val_D16,
    }
    elif selected_board=="RT-M14":
        digital_input_RT_M14_pooling()
        digital_out_val_M14=[]
        for i in range(4):
            digital_out_st1=digital_out_M14[i].get()
            digital_out_val_M14.append(digital_out_st1)
        return {
            "digital_o_M14": digital_out_val_M14,
            "digital_i_M14": digital_input_M14
        }
    else:
        digital_out_val = []
        for i in range(6):
            try:
                digital_out_st = digital_out_value[i].get()
            except Exception as e:
                # print(f"Error reading digital_out[{i}]:", e)
                digital_out_st = ""
            digital_out_val.append(digital_out_st)
        for i in range(8):
            try:
                selected_type = combobox[i].get()
            except Exception as e:
                print(f"Error reading combobox[{i}]:", e)
                selected_type = ""
            combobox_values.append(selected_type)
        digital_in_val = []
        for i in range(8):
            try:
                digital_in = digital_input_labels[i]
                digital_in_val.append(digital_in)
            except Exception as e:
                print(f"Error accessing digital input label[{i}]:", e)
                digital_in_val.append(None)
        return {
            "combobox_values": combobox_values,
            # "analog_out": analog_out_values,
            "digital_out": digital_out_val,
            "digital_in": digital_in_val,
        }
#--------------connect----------
# Create a sub-frame to hold the device info on the right
device_info_frame = tk.Frame(header_frame)
device_info_frame.pack(side='right', padx=10,pady=15)
# Inside the right-side frame, pack the labels side-by-side
device_name = tk.Label(device_info_frame, text="Device ID - ")
device_name.pack(side='left')
device_val=tk.StringVar()
device_id = tk.Entry(device_info_frame, text=device_val)
device_id.pack(side='left')
#---------disconnect-----
def disconnect(event=None):
    global client, connected,polling,tot_poll
    if client:
        client.close()
        connected = False
        polling=False
        tot_poll=False
        for r, rate in zip(radio_buttons, select_rates):
            r.config(state="normal")
        if connected==False:
            # dis_connect_img_path=resourse_path("/userdata/Remote_Terminal/images/Screenshot 2025-05-24 094416.png")
            dis_connect_img_path=resourse_path("images/Screenshot 2025-05-24 094416.png")
            dis_connect_img = Image.open(dis_connect_img_path)
            dis_connect_img=dis_connect_img.resize((25,25))
            dis_connect_icon = ImageTk.PhotoImage(dis_connect_img)
            dis_connect_insert=tk.Label(header_frame,image=dis_connect_icon,cursor="hand2")
            dis_connect_insert.image=dis_connect_icon
            dis_connect_insert.grid(row=0,column=2,pady=10,padx=10)
            dis_connect_insert.bind("<Button-1>",lambda e: connect_fun())
        print("Disconnected")
        if connected==False:
            root.bind_all("<Return>")
        messagebox.showinfo("disconnect","Device Disconnected")
polling=False
tot_poll=False
def escape_handler(event=None):
    if connected:  # check current status
        disconnect()
        stop_poll()
root.bind("<Escape>", escape_handler)

def stop_poll(event=None):
    global polling, tot_poll, selected_board
    polling = False
    tot_poll = False

    # -------- RT-D16 --------
    if selected_board == "RT-D16":
        if 'btn_in_D16' in globals():
            safe_config(btn_in_D16, state="normal")
        if 'btn_dout_D16' in globals():
            safe_config(btn_dout_D16, state="normal")

    # -------- RT-M26 --------
    elif selected_board == "RT-M26":
        safe_config(btn_dout, state="normal")
        safe_config(btn_d_in, state="normal")
        safe_config(read_button, state="normal")
        safe_config(aout_btn, state="normal")

    # -------- RT-M16 --------
    elif selected_board == "RT-M16":
        safe_config(btn_d_in_M16, state="normal")
        safe_config(read_button, state="normal")
        safe_config(aout_btn, state="normal")

    # -------- RT-M14 --------
    elif selected_board == "RT-M14":
        safe_config(read_button, state="normal")
        safe_config(aout_btn, state="normal")
        safe_config(btn_dout_M14, state="normal")
        safe_config(btn_in_M14, state="normal")

        if 'btn_in_D16' in globals():  # ✅ only use if defined
            safe_config(btn_in_M14, state="normal")

    else:
        pass
         
        

    # -------- Refresh Icon --------
    blub_path = resourse_path("images/refresh.png")
    blub_img = Image.open(blub_path).resize((25, 25))
    blub_icon = ImageTk.PhotoImage(blub_img)

    blub_insert = tk.Label(header_frame, image=blub_icon, cursor="hand2")
    blub_insert.image = blub_icon
    blub_insert.grid(row=0, column=3, pady=10, padx=10)
    blub_insert.bind("<Button-1>", lambda e: star_poll())


def star_poll(event=None):
    global polling, tot_poll, selected_board
    if not polling:
        polling = True
        tot_poll = True

    if polling and tot_poll:
        # start polling thread
        thread = threading.Thread(target=cont_polling_thread, daemon=True)
        thread.start()

        # glowing icon
        blub_glow_path = resourse_path("images/sync.png")
        blub_glow_img = Image.open(blub_glow_path).resize((25,25))
        blub_glow_icon = ImageTk.PhotoImage(blub_glow_img)

        blub_glow_insert = tk.Label(header_frame, image=blub_glow_icon, cursor="hand2")
        blub_glow_insert.image = blub_glow_icon
        blub_glow_insert.grid(row=0, column=3, pady=10, padx=10)
        blub_glow_insert.bind("<Button-1>", lambda e: stop_poll())

        # disable widgets safely
        if polling == False or selected_board == "RT-M26":
            safe_config(btn_dout, state="disabled")
            safe_config(btn_d_in, state="disabled")
            safe_config(read_button, state="disabled")
            safe_config(aout_btn, state="disabled")

        elif polling == False or selected_board == "RT-M16":
            safe_config(btn_d_in_M16, state="disabled")
            safe_config(read_button, state="disabled")
            safe_config(aout_btn, state="disabled")
        elif polling == False or selected_board == "RT-D16":
            safe_config(btn_in_D16, state="disabled")
            safe_config(btn_dout_D16, state="disabled")
        elif polling == False or selected_board == "RT-M14":
            safe_config(read_button, state="disabled")
            safe_config(aout_btn, state="disabled")
            safe_config(btn_dout_M14, state="disabled")
            safe_config(btn_in_M14, state="disabled")

        else:
            pass
    # if polling completely stopped → show refresh icon again
    if polling == False and tot_poll == False:
        blub_path = resourse_path("images/refresh.png")
        blub_img = Image.open(blub_path).resize((25,25))
        blub_icon = ImageTk.PhotoImage(blub_img)

        blub_insert = tk.Label(header_frame, image=blub_icon, cursor="hand2")
        blub_insert.image = blub_icon
        blub_insert.grid(row=0, column=3, pady=10, padx=10)
        blub_insert.bind("<Button-1>", lambda e: blub_error())

def toggle_poll(event=None):
    global polling
    if polling:
        stop_poll()
    else:
        star_poll()

root.bind("<Control_R>", toggle_poll)

if  polling==False and tot_poll==False:
    # blub_path=resourse_path("/userdata/Remote_Terminal/images/refresh.png")
    blub_path=resourse_path("images/refresh.png")
    blub_img = Image.open(blub_path)
    blub_img=blub_img.resize((25,25))
    blub_icon = ImageTk.PhotoImage(blub_img)
    blub_insert=tk.Label(header_frame,image=blub_icon,cursor="hand2")
    blub_insert.image=blub_icon
    blub_insert.grid(row=0,column=3,pady=10,padx=10)
    blub_insert.bind("<Button-1>",lambda e:blub_error())
    
def blub_error():
    messagebox.showerror("Connection" ,"Not Connected Check the Connection")
def cont_polling_thread(event=None):
    global polling, tot_poll, selected_board
    while polling and tot_poll:
        print("=======-=selected", selected_board)
        ui_settings = prepare_polling_settings()
        combobox_values = ui_settings.get("combobox_values", [])
        analog_out = ui_settings.get("analog_out", [])
        digital_in = ui_settings.get("digital_in", [])
        digital_out = ui_settings.get("digital_out", [])
        digital_RT_M16 = ui_settings.get("digital_RT_M16", [])
        digital_D16_out = ui_settings.get("digital_o_D16",[])
        digital_D16_in=ui_settings.get("digital_i_D16,",[])
        
        re.clear()
        # -------- Analog Input --------
        
        if (polling and tot_poll) and connected==True:
            try:
                if selected_board == "RT-M14":
                    root.after(0, poll_analog_inputs_RT_M14)
                    root.after(0, analog_output_RT_M14_polling)
                    root.after(0, digital_input_RT_M14_pooling)
                    root.after(0, digital_output_RT_M14)
                else:
                    pass
                read_button.config(state="disabled"),
                aout_btn.config(state="disabled")
                for i, selected_type in enumerate(combobox_values):
                    value_add = {
                        "Voltage": 0, "Current": 1, "Resistor": 2,
                        "NTC-10K": 3, "NTC-20K": 4, "PT-1000": 5,
                        "Digital": 6,
                    }.get(selected_type, None)
                    if value_add is None:
                        print(f"Unknown type selected at channel {i}")
                        continue
                    client.write_register(0 + i, value_add,unit=int(selected_settings["slave_id"]))
                    unit = unit_map.get(selected_type, "")
                    root.after(0, unit_label[i].config, {'text': unit})
                    result = client.read_holding_registers(8 + i * 2, 2,unit=int(selected_settings["slave_id"]))
                    build_modbus_read_request(selected_settings["slave_id"], 3, 8 + i, 2)
                    rx_hex = reconstruct_rx_frame(selected_settings["slave_id"], 3, result.registers)
                    re.append(rx_hex)
                    float_value = regs_to_float(result.registers, "ABCD")
                    float_digit = round(float_value, 2)
                    # text = "High" if selected_type == "Digital" and float_digit == 1.0 else f"{float_value:.2f}"
                    if selected_type == "Digital":
                        text = "High" if float_digit == 1.0 else "Low"
                    else:
                        text = f"{float_value:.2f}"
                    root.after(0, value_label[i].config, {'text': text})
                # -------- Analog Output --------
                for i, (out_type, value_str) in enumerate(analog_out):
                    try:
                        value_float = float(value_str)
                    except ValueError:
                        print(f"Invalid analog value at {i+1}: {value_str}")
                        continue
                    if not validate_value(value_float, out_type):
                        min_val, max_val = limits[out_type]
                        print(f"Analog Output {i+1} out of range ({min_val}-{max_val})")
                        continue
                    registers = float_to_regs(value_float)
                    config_address = 24 + i
                    config_value = 0 if out_type == "Voltage" else 1
                    client.write_registers(config_address, config_value,unit=int(selected_settings["slave_id"]))
                    client.write_registers(28 + i * 2, registers, unit=int(selected_settings["slave_id"]))
                # # -------- Digital Input & Output --------
                if selected_board == "RT-M26":
                    for j, state in enumerate(digital_in):
                        try:
                            digital_in_address = 6
                            v = client.read_coils(digital_in_address + j, 1,unit=int(selected_settings["slave_id"]))
                            if v.isError():
                                valu = "Error"
                            else:
                                valu = "High" if v.bits[0] else "Low"
                            root.after(0, digital_input_labels[j].config, {'text': valu})
                        except Exception as e:
                            print(f"Digital input error at {j}:", e)
                    for r, state in enumerate(digital_out):
                        values = state == "High"
                        print(f"RT-M26 DO[{r}] writing:", values)
                        client.write_coil(r, values, unit=int(selected_settings["slave_id"]))
                # -------- RT-M16 Digital Output --------
                if selected_board == "RT-M16":
                    # btn_d_in_M16.config(state="disabled")
                    for r, state in enumerate(digital_RT_M16):
                        values = state == "High"
                        print(f"RT-M16 DO[{r}] writing:", values)
                        client.write_coil(r, values, unit=int(selected_settings["slave_id"]))
                #---------RT-D16 digital-only--------------
                # if selected_board=="RT-D16":
                #     # btn_in_D16.config(state="disabled")
                #     # btn_dout_D16.config(state="disabled")
                #     root.after(0,digital_in_D16())
                #     root.after(0,digital_outputRT_D16())
                    # for j, state in enumerate(digital_D16_in):
                    #     digital_in_address = 4
                    #     v = client.read_coils(digital_in_address + j, 1,unit=int(selected_settings["slave_id"]))
                    #     if v.isError():
                    #         messagebox.showerror("Connection","Check the connection")
                    #         valu = "Error"
                    #         break
                    #     else:
                    #         valu = "High" if v.bits[0] else "Low"
                    #         # digital_input_labels[j].config,{text:valu}
                    #     root.after(0,dig_input_D16[j].config, {'text': valu})
        # -------- Digital Output --------
                    # for r, state in enumerate( digital_D16_out ):
                    #     print(f"DO[{r}] state:", state)
                    #     values = state == "High"
                    #     print(f"DO[{r}] writing:", values)
                    #     client.write_coil(r, values, unit=int(selected_settings["slave_id"]))
                if selected_board =="RT-D16": 
                    root.after(0,digital_in_D16())
                    root.after(0,digital_outputRT_D16())
        #             for j, state in enumerate(digital_D16_in):
        #                 digital_in_address = 4
        #                 v = client.read_coils(digital_in_address + j, 1,unit=selected_settings["slave_id"])
        #                 if v.isError():
        #                     messagebox.showerror("Connection","Check the connection")
        #                     valu = "Error"
        #                     break
        #                 else:
        #                     valu = "High" if v.bits[0] else "Low"
        #                     # digital_input_labels[j].config,{text:valu}
        #                 root.after(0,dig_input_D16[j].config, {'text': valu})
        # # -------- Digital Output --------
        #             for r, state in enumerate( digital_D16_out ):
        #                 values = state == "High"
        #                 client.write_coil(r, values, unit=selected_settings["slave_id"])  
                
            except Exception as e:
                print("Error during polling operation:", e)
        time.sleep(1)
comm_path=resourse_path("images/ter.png")
comm_img = Image.open(comm_path)
comm_img=comm_img.resize((30,25))
comm_icon = ImageTk.PhotoImage(comm_img)
comm_insert=tk.Label(header_frame,image=comm_icon,cursor="hand2")
comm_insert.image=comm_icon
comm_insert.grid(row=0,column=4,pady=10,padx=10)
comm_insert.bind("<Button-1>",lambda e:terminal())
select_bo_var = tk.StringVar(value="RT-M26")
select_rates = ["RT-M26","RT-M16","RT-D16","RT-M14"]
selected_board=select_bo_var.get()
def device_changing():
    global analog_input, selected_board
    global digital_input, digital_output
    global digital_input_D16, digital_output_D16
    global digital_input_M14, digital_output_M14
    global digital_output_RT_M16

    selected_board = select_bo_var.get()

    # Helper function to safely destroy widgets if they exist
    def safe_destroy(widget_name):
        if widget_name in globals():
            widget = globals()[widget_name]
            try:
                if widget and widget.winfo_exists():
                    widget.destroy()
            except:
                pass  # ignore if already destroyed or invalid

    # ---------------- RT-M16 ----------------
    if selected_board == "RT-M16":
        RT_D16 = False
        safe_destroy("digital_input")
        safe_destroy("digital_output")
        RT_M16_frame()
        safe_destroy("digital_input_D16")
        safe_destroy("digital_output_D16")
        safe_destroy("digital_input_M14")
        safe_destroy("digital_output_M14")

    # ---------------- RT-D16 ----------------
    elif selected_board == "RT-D16":
        RT_D16 = True
        RT_D16_Frame()
        safe_destroy("digital_input")
        safe_destroy("digital_output")
        safe_destroy("digital_output_RT_M16")
        safe_destroy("digital_input_M14")
        safe_destroy("digital_output_M14")

    # ---------------- RT-M26 ----------------
    elif selected_board == "RT-M26":
        safe_destroy("digital_input_D16")
        safe_destroy("digital_output_D16")
        safe_destroy("digital_input_M14")
        safe_destroy("digital_output_M14")
        RT_D16 = False
        RT_M26_frame()

    # ---------------- RT-M14 ----------------
    elif selected_board == "RT-M14":
        RT_D16 = False
        safe_destroy("digital_input_D16")
        safe_destroy("digital_output_D16")
        safe_destroy("digital_input")
        safe_destroy("digital_output")
        safe_destroy("digital_output_RT_M16")
        RT_M14_frame()

    else:
        pass

radio_buttons=[]
for i, rate in enumerate(select_rates):
    r = tk.Radiobutton(
        header_frame,
        text=rate,
        variable=select_bo_var,
        value=rate,
        command=device_changing  # call when changed
    )
    r.grid(row=0, column=5+i, sticky="w", padx=5, pady=2)
    radio_buttons.append(r)
#-------RT-M16-----

def RT_M16_frame():
    RT_D16=False
    global digital_out_value_RT_M16, btn_d_in_M16, digital_output_RT_M16
    if selected_board=="RT-M16":
        # if tot_poll==True:
        #         blub_insert.bind("<Button-1>",lambda e:star_poll())
        digital_output_RT_M16 = tk.Frame(main_frame,borderwidth="1",relief="sunken")
        digital_output_RT_M16 .grid(row=1, column=1, sticky="nsew",padx=10,pady=5)
        digital_output_RT_M16 .config(bg=rgb((245, 245, 220)))
        digital_output_RT_M16.grid_columnconfigure(0, weight=1)
        digital_output_RT_M16.grid_columnconfigure(1, weight=1)
        digital_output_RT_M16.grid_columnconfigure(2, weight=1)
        digital_output_RT_M16.grid_columnconfigure(3, weight=1)
        digital_out_value_RT_M16=[]
        for i in range(4):
            tk.Label(digital_output_RT_M16, text=f"Digital OUT - {i+1}",bg=rgb((245, 245, 220))).grid(row=i, column=0, padx=5, pady=5,sticky="w")
            com=ttk.Combobox(digital_output_RT_M16,values=("High","Low"),state="readonly",width=10)
            # com.set("Low")
            com.grid(row=i,column=1,padx=5,pady=5)
            digital_out_value_RT_M16.append(com)
            def digital_output_pooling():
                for i in range(4):
                    slave_ID=int(selected_settings["slave_id"])
                    digital_out_address=0
                    selected_value = digital_out_value_RT_M16[i].get()
                    values = True if selected_value == "High" else False
                    print("Digital_val",digital_out_value_RT_M16[i])
                    print("Address",digital_out_address+i)
                    print("value",values)
                    print("pool",bool(values))
                    result=client.write_coil(digital_out_address+i,values,unit=slave_ID)
                    if result.isError():
                        messagebox.showerror("Error response.","Check th econection")
                        break
        btn_d_in_M16=tk.Button(digital_output_RT_M16,text="Write",width=10,command=digital_output_pooling)
        btn_d_in_M16.grid(row=7,column=1,pady=10) 
        
def RT_D16_Frame():
    global digital_input_D16, dig_input_D16, btn_dout_D16
    global digital_output_D16, digital_out_D16, btn_in_D16

    # ------------------- Destroy old frames if they exist -------------------
    if 'digital_input_D16' in globals() and digital_input_D16.winfo_exists():
        digital_input_D16.destroy()
    if 'digital_output_D16' in globals() and digital_output_D16.winfo_exists():
        digital_output_D16.destroy()

    # ------------------- Digital IN Frame -------------------
    digital_input_D16 = tk.Frame(main_frame, borderwidth=1, relief="sunken", bg=rgb((245, 245, 220)))
    digital_input_D16.grid(row=0, column=0, sticky="nsew", padx=10, pady=5)

    for col in range(4):
        digital_input_D16.grid_columnconfigure(col, weight=1)

    dig_input_D16 = []
    for i in range(12):
        tk.Label(digital_input_D16, text=f"Digital IN - {i+1}", bg=rgb((245, 245, 220))).grid(row=i, column=0, padx=5, pady=5, sticky="w")
        state_label = tk.Label(digital_input_D16, text=" ", width=10, anchor="w", bg="lightgrey")
        state_label.grid(row=i, column=1, padx=5, pady=5)
        dig_input_D16.append(state_label)
    def safe_update_label(label, text):
        if label and label.winfo_exists():
            label.config(text=text)
    btn_dout_D16 = tk.Button(digital_input_D16, text="Read", width=10, command=lambda: digital_in_D16())
    btn_dout_D16.grid(row=12, column=0, columnspan=2, pady=10)

    # ------------------- Digital OUT Frame -------------------
    digital_output_D16 = tk.Frame(main_frame, borderwidth=1, relief="sunken", bg=rgb((245, 245, 220)))
    digital_output_D16.grid(row=0, column=1, sticky="nsew", padx=10, pady=5)

    for col in range(4):
        digital_output_D16.grid_columnconfigure(col, weight=1)

    digital_out_D16 = []
    for i in range(4):
        tk.Label(digital_output_D16, text=f"Digital OUT - {i+1}", bg=rgb((245, 245, 220))).grid(row=i, column=0, padx=5, pady=5, sticky="w")
        com = ttk.Combobox(digital_output_D16, values=("High", "Low"), state="readonly", width=10)
        com.grid(row=i, column=1, padx=5, pady=5)
        digital_out_D16.append(com)
    if connected:
        key_to_state = {
            0: "Low",
            1: "High"
            }        
        def select_state(event):
            key = event.char
            if key in key_to_state:
                com.set(key_to_state[key])
                print(f"Selected state: {com.get()}")
        root.bind("<Key>", select_state)
    # Button to write Digital OUT
    btn_in_D16 = tk.Button(digital_output_D16, text="Write", width=10, command=digital_output_pooling)
    btn_in_D16.grid(row=7, column=0, pady=10)
digital_o_M14 = []  # list of comboboxes
def key_high(event=None):
    key_to_cb = {
        "a": "High",
        "s": "Low"
    }
    key = event.char.lower()
    if key in key_to_cb:
        new_value = key_to_cb[key]
        # Apply new value to all comboboxes
        for com in digital_o_M14:
            com.set(new_value)
        print(f"Set all outputs to: {new_value}")
def RT_M14_frame():
    create_analog_output_frame(main_frame, count=2)
    create_analog_input_frame(main_frame,count=4)
    global  digital_input_M14,digital_out_M14 , dig_input_M14 ,digital_output_M14,btn_dout_M14,btn_in_M14
    digital_input_M14 = tk.Frame(main_frame,borderwidth="1",relief="sunken",bg="red")
    digital_input_M14.grid(row=1, column=0, sticky="nsew",padx=10,pady=5)
    digital_input_M14.config(bg=rgb((245, 245, 220)))
    digital_input_M14.grid_columnconfigure(0, weight=1)
    digital_input_M14.grid_columnconfigure(1, weight=1)
    digital_input_M14.grid_columnconfigure(2, weight=1)
    digital_input_M14.grid_columnconfigure(3, weight=1)
    dig_input_M14 = []
    for i in range(4):
        tk.Label(digital_input_M14, text=f"Digital IN - {i+1}",bg=rgb((245, 245, 220))).grid(row=i, column=0, padx=5, pady=5,sticky="w")
        state_label = tk.Label(digital_input_M14, text=" ", width=10, anchor="w",bg="lightgrey")
        state_label.grid(row=i, column=1, padx=5, pady=5)
        dig_input_M14.append(state_label)
    btn_dout_M14=tk.Button(digital_input_M14,text="Read",width=10,command=digital_input_RT_M14_pooling)
    btn_dout_M14.grid(row=13,column=0,pady=10)
    digital_output_M14 = tk.Frame(main_frame,borderwidth="1",relief="sunken")
    digital_output_M14.grid(row=1, column=1, sticky="nsew",padx=10,pady=5)
    digital_output_M14.config(bg=rgb((245, 245, 220)))
    digital_output_M14.grid_columnconfigure(0, weight=1)
    digital_output_M14.grid_columnconfigure(1, weight=1)
    digital_output_M14.grid_columnconfigure(2, weight=1)
    digital_output_M14.grid_columnconfigure(3, weight=1)
    digital_out_M14=[]
    for i in range(4):
        tk.Label(digital_output_M14, text=f"Digital OUT - {i+1}",bg=rgb((245, 245, 220))).grid(row=i, column=0, padx=5, pady=5,sticky="w")
        com=ttk.Combobox(digital_output_M14,values=("High","Low"),state="readonly",width=10)
        # com.set("Low")
        com.grid(row=i,column=1,padx=5,pady=5)
        digital_out_M14.append(com)
        digital_o_M14.append(com)


    btn_in_M14=tk.Button(digital_output_M14,text="Write",width=10,command=digital_output_RT_M14)
    btn_in_M14.grid(row=7,column=0,pady=10)

root.bind("<Key>", key_high, add="+")
def digital_in_D16():
    def safe_update_label(label, **kwargs):
        """Update a Tkinter widget only if it still exists"""
        try:
            if label and label.winfo_exists():
                label.config(**kwargs)
        except Exception:
            pass
    global dig_input_D16
    slave_id = int(selected_settings["slave_id"])
    digital_address = 4  # starting address

    for i in range(12):
        try:
            result = client.read_coils(digital_address + i, 1, unit=slave_id)
            build_modbus_read_request(selected_settings["slave_id"], 1, digital_address + i, i)
            print("result",result)
            if not result.isError():
                rx_hex = reconstruct_rx_frame_bits(selected_settings["slave_id"], 1, result.bits)
                re.append(rx_hex)
            else:
                re.append("Error")
                # messagebox.showerror("Error response", "Check the connection")
                break

            # Get the first (and only) bit
            bit_value = result.bits[0]
            value = "High" if bit_value else "Low"

            # Safely update the label if it exists
            if i < len(dig_input_D16) and dig_input_D16[i].winfo_exists():
                dig_input_D16[i].config(text=value)
            else:
                print(f"Label {i} does not exist or was destroyed")

        except Exception as e:
            if i < len(dig_input_D16) and dig_input_D16[i].winfo_exists():
                dig_input_D16[i].config(text="Error")
            print(f"Exception at coil {i}: {e}")
def digital_outputRT_D16():
    global digital_out_D16
    for i in range(4):
        slave_ID=int(selected_settings["slave_id"])
        digital_out_address=0
        selected_value = digital_out_D16[i].get()
        values = True if selected_value == "High" else False
        print("Digital_val",digital_out_D16[i])
        print("Address",digital_out_address+i)
        print("value",values)
        print("pool",bool(values))
        result=client.write_coil(digital_out_address+i,values,unit=slave_ID)
        if result.isError():
            messagebox.showerror("Error response.","Check th econection")
            break
        
def digital_output_RT_M14():
    for i in range(4):
        slave_ID=int(selected_settings["slave_id"])
        digital_out_address=0
        selected_value = digital_out_M14[i].get()
        values = True if selected_value == "High" else False
        result=client.write_coil(digital_out_address+i,values,unit=slave_ID)
        if result.isError():
            # messagebox.showerror("Error response.","Check th econection")
            break
root.mainloop()
