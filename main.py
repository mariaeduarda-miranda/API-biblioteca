from database import init_db
from livro import (
    adicionar_livro, listar_livros, buscar_livro,
    atualizar_livro, deletar_fisico, deletar_logico,
    Categoria, Status
)

def pausar():
    input("\nPressione Enter para continuar...")

def exibir_livros(livros):
    if not livros:
        print("\\nNenhum livro encontrado.")
        return

    for livro in livros:
        print(f"ID: {livro[0]}, Título: {livro[1]}, Autor: {livro[2]}")

def menu_biblioteca():
    init_db()
    while True:
        print("\nSISTEMA DE BIBLIOTECA")
        print("1 - Adicionar livro")
        print("2 - Listar livros")
        print("3 - Buscar livro por título, autor ou editora")
        print("4 - Atualizar Status")
        print("5 - Deletar livro físico (Deleta do banco de dados)")
        print("0 - Sair")

        opcao = input("Escolha uma opção: ")

        if opcao == "1":
            menu_adicionar_livro()
        elif opcao == "2":
            menu_listar_livros()
        elif opcao == "3":
            menu_buscar_livro()
        elif opcao == "4":
            menu_atualizar_status()
        elif opcao == "5":
            menu_deletar_livro()
        elif opcao == '0':
            print("\n Obrigado por usar o sistema!")
            break
        else:
            print("\nOpção inválida!")

        if opcao != "0":
            pausar()

def menu_adicionar_livro():
    print("\nADICIONAR NOVO LIVRO")

    try:
        titulo = input("Titulo: ").strip()
        if not titulo:
            print("Título é obrigatório!")
            return
        autor = input("Autor: ").strip()
        if not autor:
            print("Autor é obrigatório!")
            return
        editora = input("Editora: ").strip()
        if not editora:
            print("Editora é obrigatória!")
            return

        print("\nCategorias disponíveis:")
        print("1 - Romance")
        print("2 - Ação")
        print("3 - Ficção")
        print("4 - Comédia")
        print("5 - Suspense")
        print("6 - Terror")
        print("99 - Outros")

        categoria = int(input("Escolha a categoria: "))
        if categoria not in [1, 2, 3, 4, 5, 6, 99]:
            print("Categoria inválida!")
            return

        ano = int(input("Ano de publicação: "))
        if ano < 1000 or ano > 2030:
            print("Ano inválido!")
            return

        disponivel = input("Livro disponível? (s/n): ").lower() == "s"

        livro_id = adicionar_livro(titulo, autor, categoria, ano, disponivel, Status.ATIVO.value)
        print(f"\nLivro adicionado com sucesso! ID: {livro_id}")

    except ValueError:
        print("Digite apenas números nos campos numéricos!")
    except Exception as e:
        print(f"Erro: {e}")

def menu_listar_livros():
    print("\ndLISTAR LIVROS")

    try:
        print("1 - Listar apenas livros ativos")
        print("2 - Listar todos os livros")
        print("0 - Voltar")

        opcao = input("\nEscolha: ")

        if opcao == "1":
            livros = listar_livros(apenas_ativos=True)
            print("\nLIVROS ATIVOS:")
        elif opcao == "2":
            livros = listar_livros(apenas_ativos=False)
            print("\nTODOS OS LIVROS:")
        elif opcao == "0":
            return
        else:
            print("Opção inválida!")
            return

        exibir_livros(livros)

    except Exception as e:
        print(f"Erro ao listar: {e}")

def menu_buscar_livro():
    print("\nBUSCAR LIVROS")

    try:
        termo = input("Digite o termo (titulo, autor ou editora): ").strip()
        if not termo:
            print("Digite um termo para buscar!")
            return

        livros = buscar_livro(termo)
        print(f"\nResultados para '{termo}':")
        exibir_livros(livros)

    except Exception as e:
        print(f"Erro na busca: {e}")

def menu_atualizar_status():
    print("\nATUALIZAR STATUS")

    try:
        livro_id = int(input("Digite o ID do livro: "))

        livros = buscar_livro("")
        livro_encontrado = None

        for livro in livros:
            if livro[0] == livro_id:
                livro_encontrado = livro
                break
            if not livro_encontrado:
                print("Livro não encontrado!")
                return

            print(f"\nLivro atual:")
            exibir_livros([livro_encontrado])

            print("\nNovo status:")
            print("1 - Ativo")
            print("2 - Inativo")
            print("0 - Cancelar")

            novo_status = input("\nEscolha o novo status: ")

            if novo_status == "1":
                status_valor = Status.ATIVO.value
            elif novo_status == "2":
                status_valor = Status.INATIVO.value
            elif novo_status == "0":
                print("Operação cancelada!")
                return
            else:
                print("Status inválido!")
                return
            atualizar_livro(livro_id, status=status_valor)
            print(f"\nStatus atualizado para: {'Ativo' if status_valor == 1 else 'Inativo'}")

    except ValueError:
        print("ID deve ser um número!")
    except Exception as e:
        print(f"Erro: {e}")

def menu_deletar_livro():
    print("\nDELETAR LIVRO FÍSICO")

    try:
        livro_id = int(input("Digite o ID do livro: "))

        livros = buscar_livro("")
        livro_encontrado = None

        for livro in livros:
            if livro[0] == livro_id:
                livro_encontrado = livro
                break

            if not livro_encontrado:
                print("Livro não encontrado!")
                return

            print(f"\nLivro que será DELETADO:")
            exibir_livros([livro_encontrado])

            confirmacao = input("\nATENÇÃO: Esta ação é IRREVERSÍVEL!\n"
                                "Digite 'CONFIRMAR' para deletar: ")

            if confirmacao == "CONFIRMAR":

                if deletar_fisico(livro_id):
                    print("\n Livro deletado fisicamente!")
                    print("   (cursor.rowcount confirmou a exclusão)")
                else:
                    print("\nErro ao deletar!")
                    print("   (cursor.rowcount = 0)")

            else:
                    print("\nOperação cancelada!")

    except ValueError:
         print("ID deve ser um número!")
    except Exception as e:
         print(f"Erro: {e}")


if __name__ == "__main__":
    menu_biblioteca()


