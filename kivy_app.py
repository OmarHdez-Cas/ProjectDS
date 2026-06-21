import os
import threading
import requests
from dotenv import load_dotenv

import kivy
from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.core.window import Window
from kivy.graphics import Color, RoundedRectangle
from kivy.clock import mainthread

load_dotenv()
API_URL = os.getenv("FLASK_API_URL", "http://localhost:5000")

BG_COLOR = (0.05, 0.05, 0.08, 1)
CARD_COLOR = (0.12, 0.12, 0.16, 1)
ACCENT_PRIMARY = (0.5, 0.2, 0.9, 1)
ACCENT_SECONDARY = (0.1, 0.6, 0.8, 1)
ACCENT_DANGER = (0.8, 0.2, 0.2, 1)
TEXT_MAIN = (0.95, 0.95, 0.95, 1)
TEXT_MUTED = (0.6, 0.6, 0.65, 1)

Window.size = (900, 700)
Window.clearcolor = BG_COLOR

class RoundedButton(Button):
    def __init__(self, bg_color=ACCENT_PRIMARY, **kwargs):
        super().__init__(**kwargs)
        self.background_normal = ''
        self.background_color = (0, 0, 0, 0)
        self.bg_color = bg_color
        self.bold = True
        
        with self.canvas.before:
            Color(*self.bg_color)
            self.rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[10])
        self.bind(pos=self.update_rect, size=self.update_rect)
        
    def update_rect(self, *args):
        self.rect.pos = self.pos
        self.rect.size = self.size

class RecipeListScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        main_layout = BoxLayout(orientation='vertical', padding=30, spacing=20)
        
        title = Label(text="Plataforma de Recetas", font_size=36, bold=True, color=ACCENT_PRIMARY, size_hint_y=None, height=60)
        main_layout.add_widget(title)
        
        add_layout = BoxLayout(orientation='vertical', spacing=15, size_hint_y=None, height=200, padding=20)
        with add_layout.canvas.before:
            Color(*CARD_COLOR)
            self.add_rect = RoundedRectangle(size=add_layout.size, pos=add_layout.pos, radius=[15])
        add_layout.bind(pos=self.update_rect, size=self.update_rect)
        
        add_layout.add_widget(Label(text="Crear Nueva Receta", font_size=22, bold=True, color=TEXT_MAIN, size_hint_y=None, height=30))
        
        self.title_input = TextInput(hint_text="Título de la receta...", size_hint_y=None, height=40, background_color=(0.2, 0.2, 0.2, 1), foreground_color=TEXT_MAIN, background_normal='', background_active='', cursor_color=ACCENT_PRIMARY)
        self.ingredients_input = TextInput(hint_text="Ingredientes (separados por coma)...", size_hint_y=None, height=40, background_color=(0.2, 0.2, 0.2, 1), foreground_color=TEXT_MAIN, background_normal='', background_active='', cursor_color=ACCENT_PRIMARY)
        
        btn_layout = BoxLayout(orientation='horizontal', spacing=15, size_hint_y=None, height=45)
        submit_btn = RoundedButton(text="Guardar Receta", bg_color=ACCENT_PRIMARY)
        submit_btn.bind(on_press=self.save_recipe)
        refresh_btn = RoundedButton(text="Actualizar", bg_color=ACCENT_SECONDARY)
        refresh_btn.bind(on_press=self.load_recipes_thread)
        
        btn_layout.add_widget(submit_btn)
        btn_layout.add_widget(refresh_btn)
        
        add_layout.add_widget(self.title_input)
        add_layout.add_widget(self.ingredients_input)
        add_layout.add_widget(btn_layout)
        main_layout.add_widget(add_layout)
        
        self.scroll = ScrollView(size_hint=(1, 1))
        self.recipes_grid = GridLayout(cols=1, spacing=20, size_hint_y=None)
        self.recipes_grid.bind(minimum_height=self.recipes_grid.setter('height'))
        self.scroll.add_widget(self.recipes_grid)
        
        main_layout.add_widget(self.scroll)
        self.add_widget(main_layout)
        
    def update_rect(self, instance, value):
        self.add_rect.pos = instance.pos
        self.add_rect.size = instance.size
        
    def on_enter(self):
        self.load_recipes_thread()

    def load_recipes_thread(self, instance=None):
        self.recipes_grid.clear_widgets()
        self.recipes_grid.add_widget(Label(text="Cargando recetas...", color=ACCENT_SECONDARY, font_size=18))
        threading.Thread(target=self._fetch_recipes).start()

    def _fetch_recipes(self):
        try:
            res = requests.get(f"{API_URL}/recipes")
            if res.status_code == 200:
                self.update_ui_recipes(res.json())
            else:
                self.show_error("Error cargando recetas.")
        except:
            self.show_error("No se pudo conectar al servidor API.")

    @mainthread
    def update_ui_recipes(self, recipes):
        self.recipes_grid.clear_widgets()
        if not recipes:
            self.recipes_grid.add_widget(Label(text="No hay recetas aún. Crea una!", color=TEXT_MUTED))
        for r in recipes:
            self.add_recipe_card(r)

    @mainthread
    def show_error(self, text):
        self.recipes_grid.clear_widgets()
        self.recipes_grid.add_widget(Label(text=text, color=(1,0.3,0.3,1)))

    def add_recipe_card(self, recipe):
        card = BoxLayout(orientation='horizontal', size_hint_y=None, height=100, padding=20, spacing=15)
        with card.canvas.before:
            Color(*CARD_COLOR)
            rect = RoundedRectangle(size=card.size, pos=card.pos, radius=[15])
        def update_card_rect(instance, value, rect=rect):
            rect.pos = instance.pos
            rect.size = instance.size
        card.bind(pos=update_card_rect, size=update_card_rect)
        
        info_layout = BoxLayout(orientation='vertical', spacing=5)
        title_lbl = Label(text=recipe['title'], font_size=22, bold=True, color=TEXT_MAIN, halign='left')
        title_lbl.bind(size=title_lbl.setter('text_size'))
        ing_lbl = Label(text=f"Ingredientes: {', '.join(recipe.get('ingredients', []))}", color=TEXT_MUTED, halign='left')
        ing_lbl.bind(size=ing_lbl.setter('text_size'))
        info_layout.add_widget(title_lbl)
        info_layout.add_widget(ing_lbl)
        
        btn_layout = BoxLayout(orientation='horizontal', spacing=10, size_hint_x=None, width=230)
        btn_view = RoundedButton(text="Ver / Reseñar", size_hint=(None, None), size=(130, 45), bg_color=ACCENT_SECONDARY)
        btn_view.pos_hint = {'center_y': .5}
        btn_view.bind(on_press=lambda x: self.go_to_detail(recipe))
        
        btn_del = RoundedButton(text="Eliminar", size_hint=(None, None), size=(90, 45), bg_color=ACCENT_DANGER)
        btn_del.pos_hint = {'center_y': .5}
        btn_del.bind(on_press=lambda x: self.delete_recipe(recipe['_id']))
        
        btn_layout.add_widget(btn_view)
        btn_layout.add_widget(btn_del)
        
        card.add_widget(info_layout)
        card.add_widget(btn_layout)
        self.recipes_grid.add_widget(card)

    def save_recipe(self, instance):
        title = self.title_input.text
        ingredients = self.ingredients_input.text
        if title and ingredients:
            payload = {"title": title, "ingredients": ingredients.split(',')}
            threading.Thread(target=self._post_recipe, args=(payload,)).start()

    def _post_recipe(self, payload):
        try:
            res = requests.post(f"{API_URL}/recipes", json=payload)
            if res.status_code == 201:
                self.clear_inputs_and_reload()
        except:
            pass
            
    def delete_recipe(self, recipe_id):
        threading.Thread(target=self._delete_recipe, args=(recipe_id,)).start()
        
    def _delete_recipe(self, recipe_id):
        try:
            requests.delete(f"{API_URL}/recipes/{recipe_id}")
            self.load_recipes_thread()
        except:
            pass

    @mainthread
    def clear_inputs_and_reload(self):
        self.title_input.text = ""
        self.ingredients_input.text = ""
        self.load_recipes_thread()

    def go_to_detail(self, recipe):
        detail_screen = self.manager.get_screen('detail')
        detail_screen.set_recipe(recipe)
        self.manager.current = 'detail'

class RecipeDetailScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.recipe_id = None
        self.main_layout = BoxLayout(orientation='vertical', padding=30, spacing=20)
        
        header = BoxLayout(orientation='horizontal', size_hint_y=None, height=60, spacing=20)
        btn_back = RoundedButton(text="< Volver", size_hint_x=None, width=120, bg_color=(0.2, 0.2, 0.25, 1))
        btn_back.bind(on_press=self.go_back)
        self.title_lbl = Label(text="Receta", font_size=32, bold=True, color=ACCENT_PRIMARY, halign='left')
        self.title_lbl.bind(size=self.title_lbl.setter('text_size'))
        header.add_widget(btn_back)
        header.add_widget(self.title_lbl)
        self.main_layout.add_widget(header)
        
        self.info_lbl = Label(text="", color=TEXT_MUTED, font_size=18, size_hint_y=None, height=40, halign='left', valign='top')
        self.info_lbl.bind(size=self.info_lbl.setter('text_size'))
        self.main_layout.add_widget(self.info_lbl)
        
        review_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=60, spacing=15, padding=[0, 10, 0, 10])
        self.review_input = TextInput(hint_text="Escribe tu reseña...", background_color=(0.2, 0.2, 0.2, 1), foreground_color=TEXT_MAIN, background_normal='', background_active='', cursor_color=ACCENT_PRIMARY)
        btn_submit_review = RoundedButton(text="Enviar y Analizar", size_hint_x=None, width=150, bg_color=ACCENT_PRIMARY)
        btn_submit_review.bind(on_press=self.submit_review)
        
        review_layout.add_widget(self.review_input)
        review_layout.add_widget(btn_submit_review)
        self.main_layout.add_widget(review_layout)
        
        self.main_layout.add_widget(Label(text="Reseñas de Usuarios:", font_size=22, bold=True, color=TEXT_MAIN, size_hint_y=None, height=40, halign='left'))
        
        self.scroll = ScrollView(size_hint=(1, 1))
        self.reviews_grid = GridLayout(cols=1, spacing=15, size_hint_y=None)
        self.reviews_grid.bind(minimum_height=self.reviews_grid.setter('height'))
        self.scroll.add_widget(self.reviews_grid)
        self.main_layout.add_widget(self.scroll)
        self.add_widget(self.main_layout)

    def set_recipe(self, recipe):
        self.recipe_id = recipe['_id']
        self.title_lbl.text = recipe['title']
        self.info_lbl.text = f"Ingredientes: {', '.join(recipe.get('ingredients', []))}"
        self.load_reviews(recipe.get('reviews', []))

    def load_reviews(self, reviews):
        self.reviews_grid.clear_widgets()
        if not reviews:
            self.reviews_grid.add_widget(Label(text="Nadie ha opinado sobre esta receta. Se el primero!", color=TEXT_MUTED, italic=True, size_hint_y=None, height=40))
            return
            
        for rev in reviews:
            if 'sentiment_gemini' not in rev:
                rev['sentiment_gemini'] = rev.get('sentiment', 'N/A')
                rev['sentiment_local'] = rev.get('sentiment', 'N/A')
                
            box = BoxLayout(orientation='horizontal', size_hint_y=None, height=100, padding=15, spacing=15)
            with box.canvas.before:
                Color(*CARD_COLOR)
                rect = RoundedRectangle(size=box.size, pos=box.pos, radius=[10])
            def update_box_rect(instance, value, rect=rect):
                rect.pos = instance.pos
                rect.size = instance.size
            box.bind(pos=update_box_rect, size=update_box_rect)
            
            text_layout = BoxLayout(orientation='vertical', spacing=5)
            txt_lbl = Label(text=f'"{rev.get("text", "")}"', color=TEXT_MAIN, italic=True, font_size=16, halign='left')
            txt_lbl.bind(size=txt_lbl.setter('text_size'))
            
            sent_layout = BoxLayout(orientation='horizontal', spacing=10, size_hint_y=None, height=20)
            
            def get_color(s):
                if not s: return TEXT_MUTED
                if 'Positivo' in s: return (0.2, 0.9, 0.4, 1)
                if 'Negativo' in s: return (1, 0.3, 0.3, 1)
                if 'Neutral' in s: return (0.9, 0.9, 0.3, 1)
                return TEXT_MUTED
                
            lbl_g = Label(text=f"Gemini: {rev.get('sentiment_gemini')}", color=get_color(rev.get('sentiment_gemini')), halign='left', font_size=13, bold=True)
            lbl_g.bind(size=lbl_g.setter('text_size'))
            lbl_l = Label(text=f"Local: {rev.get('sentiment_local')}", color=get_color(rev.get('sentiment_local')), halign='left', font_size=13, bold=True)
            lbl_l.bind(size=lbl_l.setter('text_size'))
            
            sent_layout.add_widget(lbl_g)
            sent_layout.add_widget(lbl_l)
            text_layout.add_widget(txt_lbl)
            text_layout.add_widget(sent_layout)
            
            box.add_widget(text_layout)
            
            if 'id' in rev:
                btn_del_rev = RoundedButton(text="X", size_hint=(None, None), size=(40, 40), bg_color=ACCENT_DANGER)
                btn_del_rev.pos_hint = {'center_y': .5}
                btn_del_rev.bind(on_press=lambda x, rid=rev['id']: self.delete_review(rid))
                box.add_widget(btn_del_rev)
                
            self.reviews_grid.add_widget(box)

    def submit_review(self, instance):
        text = self.review_input.text
        if text and self.recipe_id:
            self.reviews_grid.add_widget(Label(text="Analizando con IA...", color=ACCENT_SECONDARY, size_hint_y=None, height=30))
            payload = {"text": text}
            threading.Thread(target=self._post_review, args=(payload,)).start()

    def _post_review(self, payload):
        try:
            res = requests.post(f"{API_URL}/recipes/{self.recipe_id}/reviews", json=payload)
            if res.status_code == 201:
                self._reload_current_recipe()
        except Exception as e:
            print(f"Error de red: {e}")
            
    def delete_review(self, review_id):
        threading.Thread(target=self._delete_review, args=(review_id,)).start()
        
    def _delete_review(self, review_id):
        try:
            requests.delete(f"{API_URL}/recipes/{self.recipe_id}/reviews/{review_id}")
            self._reload_current_recipe()
        except:
            pass
            
    def _reload_current_recipe(self):
        recipes_res = requests.get(f"{API_URL}/recipes")
        for r in recipes_res.json():
            if r['_id'] == self.recipe_id:
                self.update_ui_after_review(r.get('reviews', []))
                break

    @mainthread
    def update_ui_after_review(self, reviews):
        self.review_input.text = ""
        self.load_reviews(reviews)

    def go_back(self, instance):
        self.manager.current = 'list'
        self.manager.get_screen('list').load_recipes_thread()

class RecipeApp(App):
    title = 'Recetas'
    def build(self):
        sm = ScreenManager()
        sm.add_widget(RecipeListScreen(name='list'))
        sm.add_widget(RecipeDetailScreen(name='detail'))
        return sm

if __name__ == '__main__':
    RecipeApp().run()
