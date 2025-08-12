from textual.app import App, ComposeResult, RenderResult
from textual.screen import Screen
from textual.containers import Container
from textual.widget import Widget
from textual.widgets import DataTable, Input, Header, Static
from parquet_term.data_handler import ParquetHandler
import asyncio
from rich import markdown
from rich.text import Text




class TabularViewer(Widget):
    def __init__(self, path: str):
        super().__init__()
        self.path = path
    
    def compose(self) -> ComposeResult:
        self.dt = DataTable(show_header=True, id="data_table", name="Parquet File")
        parquet_handler = ParquetHandler(self.path).load()
        for column in parquet_handler.columns:
            self.dt.add_column(column)
        for row in parquet_handler.data:
            self.dt.add_row(*row)
 

        yield self.dt
    
    async def on_input_submitted(self, event: Input.Submitted) -> None:
        query = event.input.value
        try:
            parquet_handler = ParquetHandler(self.path).load()
            result_df = await asyncio.to_thread(parquet_handler.execute, query)

            # Get the table from the active screen
            table = self.query_one("#data_table", expect_type=DataTable)

            # Clear old data
            self.dt.clear(columns=True)

            # Add new columns and rows from result_df
            for column in parquet_handler.columns:
                self.dt.add_column(column)
            for row in result_df.to_numpy().tolist():
                self.dt.add_row(*row)

        except ValueError as e:
            self.query_error(str(e))

    def query_error(self, message: str) -> None:
        self.notify(f"SQL Error: {message}", severity="error")


class ParquetViewer(App):
    
    CSS_PATH = "parquet_term.tcss"
    BINDINGS = [("q", "quit", "Quit"),
                ("r", "refresh", "Refresh"),
                ('escape', 'app.pop_screen', 'Escape')]

    def compose(self) -> ComposeResult:
        yield Static(markdown.Markdown("# 🔍 Parquet File Explorer"), id="header")
        yield Container(
            Static(markdown.Markdown("## SQL Editor"), id="sql-editor-header"),
            Input(id="sql-editor", placeholder="Enter SQL query here...🤓"),
            id="sql-editor-container",
        )
        yield Container(
            TabularViewer(self.path),
            id="tabular-viewer-container",
        )

    def on_mount(self) -> None:
        self.theme = "dracula"

    def __init__(self, path: str):
        super().__init__()
        self.path = path

