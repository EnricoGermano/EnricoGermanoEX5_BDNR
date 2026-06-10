from neo4j import GraphDatabase

def conectar():
    driver = GraphDatabase.driver("bolt://127.0.0.1:7687", auth=("neo4j", "7d205a8d"))
    return driver 

def insert_usuario(driver):
    print("\n--- Inserir Usuario ---")
    cpf       = input("CPF: ")
    nome      = input("Nome: ")
    sobrenome = input("Sobrenome: ")
    email     = input("Email: ")
    cc        = input("CC: ")
    endereco  = input("Endereco: ")
    senha     = input("Senha: ")
    with driver.session() as session:
        session.run("""
            CREATE (:Usuario {
                cpf: $cpf, nome: $nome, sobrenome: $sobrenome,
                email: $email, cc: $cc, endereco: $endereco, senha: $senha
            })""",
            cpf=cpf, nome=nome, sobrenome=sobrenome,
            email=email, cc=cc, endereco=endereco, senha=senha)
    print("Inserido.")

def insert_vendedor(driver):
    print("\n--- Inserir Vendedor ---")
    cnpj      = input("CNPJ: ")
    nome      = input("Nome: ")
    sobrenome = input("Sobrenome: ")
    email     = input("Email: ")
    senha     = input("Senha: ")
    with driver.session() as session:
        session.run("""
            CREATE (:Vendedor {
                cnpj: $cnpj, nome: $nome, sobrenome: $sobrenome,
                email: $email, senha: $senha
            })""", 
            cnpj=cnpj, nome=nome, sobrenome=sobrenome,
            email=email, senha=senha)
    print("Inserido.")

def insert_produto(driver):
    print("\n--- Inserir Produto ---")
    nome          = input("Nome: ")
    descricao     = input("Descricao: ")
    valor         = input("Valor: ")
    vendedor_cnpj = input("CNPJ do Vendedor: ")
    with driver.session() as session:
        resultado = session.run("""
            MATCH (v:Vendedor {cnpj: $vendedor_cnpj})
            CREATE (p:Produto {
                nome: $nome, descricao: $descricao,
                valor: $valor, vendedor_cnpj: $vendedor_cnpj
            })
            CREATE (v)-[:VENDE]->(p)
            RETURN p
        """,
            nome=nome, descricao=descricao,
            valor=valor, vendedor_cnpj=vendedor_cnpj)

        if resultado.single() is None:
            print("Vendedor nao encontrado. Produto nao inserido.")
            return

    print("Inserido")

def insert_compra(driver):
    print("\n--- Inserir Compra ---")
    cliente_cpf = input("CPF do Cliente: ")
    produto_nome = input("Nome do Produto: ")
    with driver.session() as session:
        resultado = session.run("""
            MATCH (u:Usuario {cpf: $cpf})
            MATCH (p:Produto {nome: $nome})
            CREATE (u)-[r:COMPROU]->(p)
            RETURN r
        """, cpf=cliente_cpf, nome=produto_nome)
        
        if resultado.single() is None:
            print("Usuario ou Produto nao encontrado. Compra nao inserida.")
            return
            
    print("Inserido.")


def search_usuario(driver):
    print("\n--- Buscar Usuario ---")
    print("1. Por CPF  2. Listar todos")
    op = input("Opcao: ")
    with driver.session() as session:
        if op == "1":
            cpf = input("CPF: ")
            rows = session.run("MATCH (u:Usuario {cpf: $cpf}) RETURN u", cpf=cpf)
        else:
            rows = session.run("MATCH (u:Usuario) RETURN u")
        resultados = list(rows)
        if not resultados:
            print("Nenhum encontrado.")
        for row in resultados:
            print(dict(row["u"]))

def search_vendedor(driver):
    print("\n--- Buscar Vendedor ---")
    print("1. Por CNPJ  2. Listar todos")
    op = input("Opcao: ")
    with driver.session() as session:
        if op == "1":
            cnpj = input("CNPJ: ")
            rows = session.run("MATCH (v:Vendedor {cnpj: $cnpj}) RETURN v", cnpj=cnpj)
        else:
            rows = session.run("MATCH (v:Vendedor) RETURN v")
        resultados = list(rows)
        if not resultados:
            print("Nenhum encontrado.")
        for row in resultados:
            print(dict(row["v"]))

def search_produto(driver):
    print("\n--- Buscar Produto ---")
    print("1. Por nome  2. Listar todos")
    op = input("Opcao: ")
    with driver.session() as session:
        if op == "1":
            nome = input("Nome: ")
            rows = session.run("MATCH (p:Produto {nome: $nome}) RETURN p", nome=nome)
        else:
            rows = session.run("MATCH (p:Produto) RETURN p")
        resultados = list(rows)
        if not resultados:
            print("Nenhum encontrado.")
        for row in resultados:
            print(dict(row["p"]))

def search_compra(driver):
    print("\n--- Buscar Compra ---")
    print("1. Por CPF do cliente  2. Listar todas")
    op = input("Opcao: ")
    with driver.session() as session:
        if op == "1":
            cpf = input("CPF: ")
            rows = session.run("""
                MATCH (u:Usuario {cpf: $cpf})-[:COMPROU]->(p:Produto)
                RETURN u.nome AS cliente, p.nome AS produto, p.valor AS valor
            """, cpf=cpf)
        else:
            rows = session.run("""
                MATCH (u:Usuario)-[:COMPROU]->(p:Produto)
                RETURN u.nome AS cliente, p.nome AS produto, p.valor AS valor
            """)
        resultados = list(rows)
        if not resultados:
            print("Nenhum encontrado.")
        for row in resultados:
            print(f"  Cliente: {row['cliente']} | Produto: {row['produto']} | Valor: {row['valor']}")

def menu():
    driver = conectar()
    while True:
        print("\n=== MERCADO LIVRE - NEO4J ===")
        print("1. Inserir")
        print("2. Buscar")
        print("0. Sair")
        op = input("Opcao: ")

        if op == "1":
            print("1. Usuario  2. Vendedor  3. Produto  4. Compra")
            sub = input("Opcao: ")
            if sub == "1": insert_usuario(driver)
            elif sub == "2": insert_vendedor(driver)
            elif sub == "3": insert_produto(driver)
            elif sub == "4": insert_compra(driver)
            else: print("Opcao invalida.")

        elif op == "2":
            print("1. Usuario  2. Vendedor  3. Produto  4. Compra")
            sub = input("Opcao: ")
            if sub == "1": search_usuario(driver)
            elif sub == "2": search_vendedor(driver)
            elif sub == "3": search_produto(driver)
            elif sub == "4": search_compra(driver)
            else: print("Opcao invalida.")

        elif op == "0":
            driver.close()
            break
        else:
            print("Opcao invalida.")

if __name__ == "__main__":
    menu()