from dataclasses import dataclass

from br_legislacao_nucleo.consolidacao.acao_alteracao import AcaoAlteracao


@dataclass(frozen=True, slots=True)
class AlteracaoDispositivo:
    """Uma alteração pontual, como "a Lei nº 9/2020 revoga a alínea b do inciso I do art. 1º".

    `dispositivo` é o caminho dentro do artigo, como ("I", "b)"); vazio indica o caput ou, em
    `substituir_bloco`, `acrescentar` e `revogar`, o artigo inteiro. Em `acrescentar`,
    é o dispositivo depois do qual o texto entra. `artigo` vazio procura no documento inteiro,
    para tabelas e itens de listas anexas. Em `revogar`, `texto` guarda o nome do dispositivo.
    """

    lei: str
    artigo: str
    acao: AcaoAlteracao
    dispositivo: tuple[str, ...] = ()
    texto: str = ""

    def __str__(self) -> str:
        return f"{self.lei}, {self.acao}, art. {self.artigo} {' '.join(self.dispositivo)}".strip()
