import socketio
from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, Input, Label
from textual.containers import VerticalScroll
from login_screen.login_screen import LoginScreen

sio = socketio.AsyncClient()

class NodeChatApp(App):
    CSS_PATH = "chat_screen.tcss"

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        yield VerticalScroll(id="chat-box")
        yield Input(placeholder="Waiting for login...", id="msg-input")
        yield Footer()

    async def on_mount(self) -> None:
        """Initialize connection and handlers."""
        self.username = None
        self.log_widget = self.query_one("#chat-box", VerticalScroll)

        # Push the screen. When it dismisses, it triggers login_callback
        self.push_screen(LoginScreen(), self.login_callback)

    # Make this ASYNC so we can await the socket connection!
    async def login_callback(self, entered_username: str) -> None:
        self.username = entered_username
        
        # Update UI to show we are logged in
        self.query_one("#msg-input", Input).placeholder = f"Message as {self.username}..."
        
        # Fixed: Changed .mount to .write since we are using RichLog
        welcome_text = Label(f"[italic yellow]{self.username} joined![/]")
        self.log_widget.mount(welcome_text)
        
        # --- SOCKET HANDLERS ---
        # We define them here so they have access to 'self' and execute AFTER login
        
        @sio.event
        async def connect():
            connected_text = Label("[bold green]Connected to Node Server![/]")
            self.log_widget.mount(connected_text)

        @sio.event
        async def disconnect():
            disconnect_text = Label("[bold red]Youre Disconnected from server. Try reconnecting[/]")
            self.log_widget.mount(disconnect_text)
            self.query_one("Input",Input).disabled = True

        @sio.on("chat message")
        async def on_chat_message(data):
            user = data.get('username', 'Anon')
            msg = data.get('message', '')
            
            if user == self.username:
                text_message = Label(f"[bold green]Me[/]: {msg}",classes="message me")
            else:
                text_message = Label(f"[bold cyan]{user}[/]: {msg}",classes="message them")

            self.log_widget.mount(text_message)
            self.log_widget.scroll_down()
        # --- CONNECT TO SERVER ---
        try:
            await sio.connect('http://localhost:3000')
        except Exception as e:
            Connection_error_text = Label(f"[bold red]Connection Error: {e}[/]") 
            self.log_widget.mount(Connection_error_text)

    async def on_input_submitted(self, event: Input.Submitted) -> None:
        if event.input.id != "msg-input":
            return
        """Handle Enter key press in the chat box."""
        value = event.value.strip()
        
        if not value or not self.username:
            return

        payload = {
            "username": self.username,
            "message": value
        }
        
        await sio.emit("chat message", payload)
        
        # Clear input
        self.query_one("#msg-input", Input).value = ""