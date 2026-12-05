"""Gera arquivos de texto fictícios para o MVP local."""
from app import adjustment_importer, config, program_approver, program_registrar
from app.demo_fixtures import fixture_bytes

EXAMPLES = (
    (2026, "Malharia Exemplo", "DEMO-101", "aprovado"),
    (2026, "Estúdio Têxtil Fictício", "DEMO-202", "ajustado"),
    (2025, "Malharia Exemplo", "DEMO-303", "original"),
)


def write_fixture(path, *, revised=False):
    if path.is_symlink() or path.resolve() != path:
        raise ValueError("O arquivo demonstrativo não pode redirecionar caminhos.")
    try:
        with path.open("xb") as stream:
            stream.write(fixture_bytes(path.name, revised=revised))
    except FileExistsError:
        pass


def generate(data_dir=config.DEMO_PATH):
    data_dir = data_dir.absolute()
    repository = data_dir / "repository"
    uploads = data_dir / "uploads"
    revisions = uploads / "novo_ajuste"
    for folder in (data_dir, repository, uploads, revisions):
        if folder.is_symlink() or folder.resolve() != folder:
            raise ValueError("A pasta demonstrativa não pode redirecionar arquivos.")
        folder.mkdir(exist_ok=True)

    for year, client, code, status in EXAMPLES:
        original = uploads / f"{code}.000"
        adjusted = uploads / f"{code}.112"
        write_fixture(original)
        write_fixture(adjusted)

        result = program_registrar.register_program(year, client, code, original, repository=repository)
        if result["status"] == "cadastrado" and status != "original":
            result = adjustment_importer.import_adjustment(adjusted.name, repository=repository,
                                                            usb=uploads, replace=False)
            if status == "aprovado" and result["status"] == "importado":
                program_approver.approve_program(year, client, code, repository=repository)

    write_fixture(uploads / "DEMO-404.000")
    write_fixture(uploads / "DEMO-404.112")
    write_fixture(revisions / "DEMO-404.112", revised=True)


if __name__ == "__main__":
    generate()
    print("Demonstração disponível em demo_data. Use demo_data/uploads para testar os envios.")
