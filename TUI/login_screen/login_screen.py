from textual.screen import Screen
from textual.widgets import Input, Label
from textual.containers import Vertical, Center, Middle

class LoginScreen(Screen):
    CSS_PATH = "login_screen.tcss" 

    def compose(self):
        with Center():
            with Middle():
                with Vertical(id="Login-Container"):
                    yield Label("Terminal Chat Matrix")
                    yield Input(placeholder="Enter name to join", id="login-input")

    def on_input_submitted(self, event: Input.Submitted) -> None:
        username = event.value.strip()
        if username:
            self.dismiss(username)