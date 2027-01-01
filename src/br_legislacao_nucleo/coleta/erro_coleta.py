class ErroColeta(RuntimeError):
    """Falha ao baixar um endereço; `temporaria` indica se vale a pena tentar de novo."""

    def __init__(
        self, motivo: str, *, url: str, temporaria: bool, status_http: int | None = None
    ) -> None:
        status = f" (HTTP {status_http})" if status_http else ""
        super().__init__(f"{motivo}{status}: {url}")
        self.url = url
        self.temporaria = temporaria
        self.status_http = status_http
