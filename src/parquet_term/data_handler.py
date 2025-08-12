from dataclasses import dataclass
import typing
import pandas 
import duckdb
import tentaclio

@dataclass
class ColumnName:
    name: str
    type: str

    def __str__(self):
        return f"{self.name} ({self.type})"
    

class ParquetHandler():
    def __init__(self, path):
        self.path: str = path
        self.data: typing.List[pandas.Series] = []
        self.columns: typing.List[ColumnName] = []
        self._df_data: pandas.DataFrame = None
        self.duckdb_connection = duckdb.connect()
        


    def __retrieve_pandas(self) -> pandas.DataFrame:
        with tentaclio.open(self.path, 'rb') as file:
            df = pandas.read_parquet(file)
        if df.empty:
            raise ValueError("No data found in the Parquet file.")
        self._df_data = df
        return df

    def __register_duckdb(self) -> None:
        if not self._df_data.empty:
            self.duckdb_connection.register('data', self._df_data)
            
    def load(self) -> "ParquetLoader":

        self.__retrieve_pandas()
        self.__register_duckdb()

        if self._df_data.empty:
            raise ValueError("No data found in the Parquet file.")

        for column in self._df_data.columns:
            column_type = str(self._df_data[column].dtype)
            self.columns.append(f"{ColumnName(name=column, type=column_type)}")
        for row in self._df_data.itertuples(index=False):
            self.data.append(row)
        return self

    def execute(self, query: str) -> pandas.DataFrame:
        try:
            return self.duckdb_connection.execute(query).df()
        except Exception as e:
            raise ValueError(f"SQL execution error: {e}")