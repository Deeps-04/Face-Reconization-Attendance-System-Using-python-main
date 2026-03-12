import os.path
import tkinter as tk
from datetime import datetime

import csv

import cv2
import face_recognition
from PIL import Image,ImageTk
import util

class App:
    def __init__(self):
        self.main_window = tk.Tk()
        self.main_window.geometry("1200x520+350+110")

        self.login_button_main_window = util.get_button(self.main_window,"Mark Attendance",'green',self.login)
        self.login_button_main_window.place(x=750, y=300)

        self.register_new_user_button_main_window = util.get_button(self.main_window,"Register New User",'grey',
                                                                    self.register_new_user,fg='black')
        self.register_new_user_button_main_window.place(x=750, y=400)

        self.welcome_label = util.get_img_label(self.main_window)
        self.welcome_label.place(x=10,y=0,width=700,height=500)

        self.add_webcam(self.welcome_label)

        self.db_dir = './db'
        if not os.path.exists(self.db_dir):
            os.mkdir(self.db_dir)


    def add_webcam(self,label):
        if 'cap' not in self.__dict__:
            self.cap = cv2.VideoCapture(0)

        self._label = label

        self.process_webcam()

    def process_webcam(self):
        ret,frame=self.cap.read()
        self.most_recent_capture_arr= frame

        img=cv2.cvtColor(self.most_recent_capture_arr,cv2.COLOR_BGR2RGB)
        self.most_recent_capture_pil = Image.fromarray(img)

        imgtk = ImageTk.PhotoImage(image=self.most_recent_capture_pil)
        self._label.imgtk = imgtk
        self._label.configure(image=imgtk)

        self._label.after(20,self.process_webcam)


    def login(self):
        unknown_img_path = './.tmp.jpg'
        cv2.imwrite(unknown_img_path, self.most_recent_capture_arr)

        unknown_image = face_recognition.load_image_file(unknown_img_path)
        unknown_encodings = face_recognition.face_encodings(unknown_image)

        name = 'unknown_person' 

        if len(unknown_encodings) > 0:
            encoding_to_check = unknown_encodings[0]
            for file in os.listdir(self.db_dir):
                if file.endswith((".jpg", ".png", ".jpeg")):
                    known_image_path = os.path.join(self.db_dir, file)
                    known_image = face_recognition.load_image_file(known_image_path)
                    known_encodings = face_recognition.face_encodings(known_image)
                    
                    if len(known_encodings) > 0:
                        match = face_recognition.compare_faces([known_encodings[0]], encoding_to_check)
                        if match[0]:
                            name = os.path.splitext(file)[0]
                            break

        if name in ['unknown_person', 'no_person_found']:
            util.msg_box('User Not Found', 'Unknown User. Please Register New User.')
        else:
            util.msg_box('User Found', f'Attendance Marked for {name}')
            file_exists = os.path.isfile('attendance.csv')
            with open('attendance.csv', mode='a', newline='') as file:
                writer = csv.writer(file)
                if not file_exists:
                    writer.writerow(['Name', 'Time'])
                writer.writerow([name, datetime.now().strftime('%Y-%m-%d %H:%M:%S')])

        if os.path.exists(unknown_img_path):
            os.remove(unknown_img_path)

    def register_new_user(self):
        self.register_new_user_window = tk.Toplevel(self.main_window)
        self.register_new_user_window.geometry("1200x520+370+120")

        self.accept_button_register_new_user_window = util.get_button(self.register_new_user_window, 'Accept', 'green', self.accept_register_new_user)
        self.accept_button_register_new_user_window.place(x=750, y=300)

        self.try_again_button_register_new_user_window = util.get_button(self.register_new_user_window, 'Try again', 'red', self.try_again_register_new_user)
        self.try_again_button_register_new_user_window.place(x=750, y=400)

        self.capture_label = util.get_img_label(self.register_new_user_window)
        self.capture_label.place(x=10, y=0, width=700, height=500)

        self.add_img_to_label(self.capture_label)

        self.entry_text_register_new_user = util.get_entry_text(self.register_new_user_window)
        self.entry_text_register_new_user.place(x=750, y=150)

        self.text_label_register_new_user = util.get_text_label(self.register_new_user_window, 'Please, \ninput username:')
        self.text_label_register_new_user.place(x=750, y=70)

    def try_again_register_new_user(self):
        self.register_new_user_window.destroy()

    def add_img_to_label(self, label):
        imgtk = ImageTk.PhotoImage(image=self.most_recent_capture_pil)
        label.imgtk = imgtk
        label.configure(image=imgtk)

        self.register_new_user_capture = self.most_recent_capture_arr.copy()

    def start(self):
        self.main_window.mainloop()

    def accept_register_new_user(self):
        name = self.entry_text_register_new_user.get(1.0, "end-1c").strip()

        if not name:
            util.msg_box('Error', 'Please enter a name.')
            return

        
        face_locations = face_recognition.face_locations(self.register_new_user_capture)
        if len(face_locations) == 0:
            util.msg_box('No Face Detected', 'Please look clearly at the camera.')
            return

        save_path = os.path.join(self.db_dir, f'{name}.jpg')
        success = cv2.imwrite(save_path, self.register_new_user_capture)

        if success:
            util.msg_box('Success!', f'{name} is registered successfully!')
            self.register_new_user_window.destroy()
        else:
            util.msg_box('Error', 'Failed to save image to db folder.')




if __name__ == "__main__":
    app = App()
    app.start()
