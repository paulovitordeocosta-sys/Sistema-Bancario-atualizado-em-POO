from abc import ABC, abstractmethod
from datetime import date
import textwrap

# Classe base para transações (interface)
class Transacao(ABC):
    @abstractmethod
    def registrar(self, conta):
        pass

# Classe para depósito
class Deposito(Transacao):
    def __init__(self, valor):
        self.valor = valor

    def registrar(self, conta):
        return conta.depositar(self.valor)

# Classe para saque
class Saque(Transacao):
    def __init__(self, valor):
        self.valor = valor

    def registrar(self, conta):
        return conta.sacar(self.valor)

# Classe Cliente (abstrata)
class Cliente:
    def __init__(self, endereco):
        self.endereco = endereco
        self.contas = []

    def realizar(self, transacao):
        transacao.registrar(self.contas[0])  # Assume a primeira conta por simplicidade

    def adicionar_conta(self, conta):
        self.contas.append(conta)

# Classe PessoaFisica (herda de Cliente)
class PessoaFisica(Cliente):
    def __init__(self, cpf, nome, data_nascimento, endereco):
        super().__init__(endereco)
        self.cpf = cpf
        self.nome = nome
        self.data_nascimento = data_nascimento

# Classe Historico
class Historico:
    def __init__(self):
        self.transacoes = []

    def adicionar_transacao(self, transacao):
        self.transacoes.append(transacao)

# Classe Conta (abstrata)
class Conta:
    def __init__(self, numero, cliente):
        self._saldo = 0.0
        self._numero = numero
        self._agencia = "0001"
        self._cliente = cliente
        self._historico = Historico()
        cliente.adicionar_conta(self)

    @property
    def saldo(self):
        return self._saldo

    @property
    def numero(self):
        return self._numero

    @property
    def agencia(self):
        return self._agencia

    @property
    def cliente(self):
        return self._cliente

    @property
    def historico(self):
        return self._historico

    def adicionar_transacao(self, transacao):
        self._historico.adicionar_transacao(transacao)

# Classe ContaCorrente (herda de Conta)
class ContaCorrente(Conta):
    def __init__(self, numero, cliente):
        super().__init__(numero, cliente)
        self._limite = 500.0
        self._limite_saques = 3

    def depositar(self, valor):
        if valor > 0:
            self._saldo += valor
            self.adicionar_transacao(Deposito(valor))
            return True
        return False

    def sacar(self, valor):
        if (valor > 0 and valor <= self._saldo and valor <= self._limite and
            self._limite_saques > 0):
            self._saldo -= valor
            self._limite_saques -= 1
            self.adicionar_transacao(Saque(valor))
            return True
        return False

    @property
    def limite(self):
        return self._limite

    @property
    def limite_saques(self):
        return self._limite_saques

# Função de menu
def menu():
    menu_text = """
    ================= MENU =================
    [d] Depositar
    [s] Sacar
    [e] Extrato
    [nu] Novo Usuário
    [nc] Nova Conta
    [lc] Listar Contas
    [q] Sair
    => """
    return input(textwrap.dedent(menu_text)).lower()

# Funções de operação
def criar_usuario(clientes):
    cpf = input("Informe o CPF (somente números): ").strip()
    nome = input("Informe o nome completo: ").strip()
    data_nascimento = input("Informe a data de nascimento (dd/mm/aaaa): ").strip()
    endereco = input("Informe o endereço (logradouro, nro - bairro - cidade/sigla_estado): ").strip()
    clientes.append(PessoaFisica(cpf, nome, date.fromisoformat(data_nascimento.replace('/', '-')), endereco))
    print("Usuário criado com sucesso!")

def criar_conta(numero_conta, clientes, contas):
    if not clientes:
        print("Erro: Nenhum usuário cadastrado.")
        return
    cpf = input("Informe o CPF do usuário: ").strip()
    cliente = next((c for c in clientes if c.cpf == cpf), None)
    if cliente:
        conta = ContaCorrente(numero_conta, cliente)
        contas.append(conta)
        print(f"Conta {numero_conta} criada com sucesso!")
    else:
        print("Erro: Usuário não encontrado.")

def depositar(contas):
    if not contas:
        print("Erro: Nenhuma conta cadastrada.")
        return
    num_conta = int(input("Informe o número da conta: "))
    conta = next((c for c in contas if c.numero == num_conta), None)
    if conta:
        valor = float(input("Informe o valor do depósito: "))
        if conta.depositar(valor):
            print(f"Depósito de R$ {valor:.2f} realizado com sucesso!")
        else:
            print("Falha no depósito.")
    else:
        print("Conta não encontrada.")

def sacar(contas):
    if not contas:
        print("Erro: Nenhuma conta cadastrada.")
        return
    num_conta = int(input("Informe o número da conta: "))
    conta = next((c for c in contas if c.numero == num_conta), None)
    if conta:
        valor = float(input("Informe o valor do saque: "))
        if conta.sacar(valor):
            print(f"Saque de R$ {valor:.2f} realizado com sucesso!")
        else:
            print("Falha no saque. Verifique saldo, limite ou número de saques.")
    else:
        print("Conta não encontrada.")

def exibir_extrato(contas):
    if not contas:
        print("Erro: Nenhuma conta cadastrada.")
        return
    num_conta = int(input("Informe o número da conta: "))
    conta = next((c for c in contas if c.numero == num_conta), None)
    if conta:
        print("\n========== EXTRATO ==========")
        print(f"Agência: {conta.agencia} | Conta: {conta.numero} | Titular: {conta.cliente.nome}")
        transacoes = [f"{type(t).__name__}: R$ {t.valor:.2f}" for t in conta.historico.transacoes]
        print("Transações:" + ("\n" + "\n".join(transacoes) if transacoes else " Nenhuma"))
        print(f"Saldo: R$ {conta.saldo:.2f}")
        print("==============================\n")
    else:
        print("Conta não encontrada.")

def listar_contas(contas):
    if not contas:
        print("Nenhuma conta cadastrada.")
        return
    print("\n========== CONTAS CADASTRADAS ==========")
    for conta in contas:
        print(f"Agência: {conta.agencia} | Conta: {conta.numero} | Titular: {conta.cliente.nome}")
    print("========================================\n")

# Função principal
def main():
    clientes = []
    contas = []
    proximo_numero_conta = 1

    while True:
        opcao = menu()

        if opcao == "nu":
            criar_usuario(clientes)
        elif opcao == "nc":
            criar_conta(proximo_numero_conta, clientes, contas)
            proximo_numero_conta += 1
        elif opcao == "lc":
            listar_contas(contas)
        elif opcao == "d":
            depositar(contas)
        elif opcao == "s":
            sacar(contas)
        elif opcao == "e":
            exibir_extrato(contas)
        elif opcao == "q":
            print("👋 Obrigado por usar o sistema bancário. Até logo!")
            break
        else:
            print("Opção inválida, tente novamente.")
        input("Pressione Enter para continuar...")

if __name__ == "__main__":
    main()