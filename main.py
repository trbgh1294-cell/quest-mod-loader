import os
import shutil
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.core.window import Window
from kivy.metrics import dp
from kivy.clock import Clock
import subprocess

class ModLoaderUI(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.padding = dp(20)
        self.spacing = dp(15)
        
        header = Label(text="Quest 3 Mod Injector", font_size=dp(32), size_hint_y=None, height=dp(60))
        self.add_widget(header)
        
        self.status_label = Label(text="Scanning installed games...", font_size=dp(20), size_hint_y=None, height=dp(40))
        self.add_widget(self.status_label)
        
        scroll = ScrollView(size_hint_y=0.6)
        self.game_list = GridLayout(cols=1, size_hint_y=None, spacing=dp(10))
        self.game_list.bind(minimum_height=self.game_list.setter('height'))
        scroll.add_widget(self.game_list)
        self.add_widget(scroll)
        
        self.inject_btn = Button(text="INJECT MODS", font_size=dp(30), size_hint_y=None, height=dp(80), background_color=(0.2, 0.8, 0.2, 1))
        self.inject_btn.disabled = True
        self.inject_btn.bind(on_press=self.inject_mods)
        self.add_widget(self.inject_btn)
        
        self.selected_game = None
        self.mods_to_inject = []
        Clock.schedule_once(lambda dt: self.scan_games())

    def scan_games(self):
        self.game_list.clear_widgets()
        try:
            result = subprocess.run(['pm', 'list', 'packages', '-f'], capture_output=True, text=True)
            packages = [p for p in result.stdout.strip().split('\n') if '=' in p]
            
            game_pkgs = [p.split('=')[1] for p in packages 
                         if 'com.' in p and not any(x in p for x in ['android.', 'com.android.', 'com.meta.', 'com.oculus.'])]
            
            if not game_pkgs:
                self.status_label.text = "No sideloaded games found."
                return
                
            for pkg in game_pkgs[:20]:
                btn = Button(text=pkg, font_size=dp(24), size_hint_y=None, height=dp(70))
                btn.package_name = pkg
                btn.bind(on_press=self.select_game)
                self.game_list.add_widget(btn)
                
            self.status_label.text = f"Found {len(game_pkgs)} games. Select one."
        except Exception as e:
            self.status_label.text = f"Scan failed: {str(e)}"

    def select_game(self, instance):
        self.selected_game = instance.package_name
        mod_dir = f"/sdcard/QuestMods/{self.selected_game}/"
        self.mods_to_inject = []
        
        if os.path.exists(mod_dir):
            self.mods_to_inject = [os.path.join(mod_dir, f) for f in os.listdir(mod_dir) if f.endswith('.so')]
            
        count = len(self.mods_to_inject)
        self.status_label.text = f"Selected: {self.selected_game}\nPlace .so files in /sdcard/QuestMods/{self.selected_game}/\nFound {count} mods ready."
        self.inject_btn.disabled = False

    def inject_mods(self, instance):
        if not self.selected_game: return
        target_dir = f"/sdcard/Android/data/{self.selected_game}/files/"
        
        try:
            os.makedirs(target_dir, exist_ok=True)
            injected = 0
            for mod_path in self.mods_to_inject:
                dest = os.path.join(target_dir, os.path.basename(mod_path))
                shutil.copy2(mod_path, dest)
                injected += 1
            self.status_label.text = f"SUCCESS: Injected {injected} mods into {self.selected_game}"
        except PermissionError:
            self.status_label.text = "PERMISSION DENIED. Grant 'All Files Access' in Android settings."
        except Exception as e:
            self.status_label.text = f"FAILED: {str(e)}"

class ModLoaderApp(App):
    def build(self):
        Window.clearcolor = (0.05, 0.05, 0.05, 1)
        return ModLoaderUI()

if __name__ == '__main__':
    ModLoaderApp().run()
