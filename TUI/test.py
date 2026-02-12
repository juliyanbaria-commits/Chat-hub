import socketio
from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, Input, RichLog
from textual.containers import Vertical
from rich import align

# 1. Setup Async Socket
sio = socketio.AsyncClient()

class NodeChatApp(App):
    CSS = """
    Screen {
        layout: vertical;
        background: #1e1e1e;
    }
    
    #chat-box {
        height: 1fr;
        border: solid #00ff00; 
        background: #252526;
        color: #cccccc;
    }
    
    Input {
        dock: bottom;
        border: heavy #007acc;
    }
    .myself{
        margin-right:0;
    }
    """

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        yield RichLog(id="chat-box", markup=True)
        # Specific box for username  ======FIX COMING UP SOON=======
        yield Input(placeholder="Enter your username to join...", id="msg-input")
        yield Footer()

    async def on_mount(self) -> None:
        """Initialize connection and handlers."""
        self.username = None  # We don't have a name yet
        self.log_widget = self.query_one("#chat-box", RichLog)
        
        # --- SOCKET HANDLERS ---
        
        @sio.event
        async def connect():
            self.log_widget.write("[bold green]Connected to Node Server![/]")

        @sio.event
        async def disconnect():
            self.log_widget.write("[bold red]Disconnected from server.[/]")

        # MATCH YOUR SERVER EVENT NAME: "chat message"
        @sio.on("chat message")
        async def on_chat_message(data):
            # server sends: { "username": "...", "message": "..." }
            user = data.get('username', 'Anon')
            msg = data.get('message', '')
            
            # Formatting: If it's me, make it green; else, make it cyan
            if user == self.username:
                self.log_widget.write(f"[bold green]{user}[/]: {msg}")
            else:
                self.log_widget.write(f"[bold cyan]{user}[/]: {msg}")

        # --- CONNECT ---
        try:
            await sio.connect('http://localhost:3000')
        except Exception as e:
            self.log_widget.write(f"[bold red]Connection Error: {e}[/]")

    async def on_input_submitted(self, event: Input.Submitted) -> None:
        """Handle Enter key press."""
        value = event.value.strip()
        if not value:
            return

        input_widget = self.query_one("#msg-input", Input)

        # STATE 1: If we don't have a username yet, set it.
        if self.username is None:
            self.username = value
            self.log_widget.write(f"[italic]Welcome, {self.username}![/]")
            
            # Change the input box to "Chat mode"
            input_widget.placeholder = f"Message as {self.username}..."
            input_widget.value = ""
            return

        # STATE 2: We have a username, so send a message.
        payload = {
            "username": self.username,
            "message": value
        }
        
        # Emit exactly what the server expects
        await sio.emit("chat message", payload)
        
        # Clear input
        input_widget.value = ""

if __name__ == "__main__":
    app = NodeChatApp()
    app.run()
