import secrets
import string
from sqlite3 import connect

## Funções para manipulação do banco de dados


def criar_tabela():
    conn = connect('banco.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            empresa TEXT NOT NULL,
            nome TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            senha TEXT NOT NULL,
            codigo TEXT UNIQUE NOT NULL
        )
    ''')

    cursor.execute("PRAGMA table_info(usuarios)")
    existing_columns = [row[1] for row in cursor.fetchall()]
    if 'codigo' not in existing_columns:
        cursor.execute('ALTER TABLE usuarios ADD COLUMN codigo TEXT')
        cursor.execute('SELECT id FROM usuarios WHERE codigo IS NULL OR codigo = ""')
        for (usuario_id,) in cursor.fetchall():
            codigo = gerar_codigo_usuario()
            while True:
                cursor.execute('SELECT 1 FROM usuarios WHERE codigo = ?', (codigo,))
                if cursor.fetchone() is None:
                    break
                codigo = gerar_codigo_usuario()
            cursor.execute('UPDATE usuarios SET codigo = ? WHERE id = ?', (codigo, usuario_id))

    def column_type(table_name, column_name):
        cursor.execute(f"PRAGMA table_info({table_name})")
        for row in cursor.fetchall():
            if row[1] == column_name:
                return row[2].upper()
        return None

    def is_text_pk(table_name, column_name):
        cursor.execute(f"PRAGMA table_info({table_name})")
        for row in cursor.fetchall():
            if row[1] == column_name:
                return row[2].upper() == 'TEXT' and row[5] == 1
        return False

    def needs_project_rebuild():
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='projetos'")
        if cursor.fetchone() is None:
            return True
        if not is_text_pk('projetos', 'id'):
            return True
        if column_type('tarefas', 'projeto_id') != 'TEXT':
            return True
        for table_name in ['riscos', 'pendencias', 'licoes', 'solicitacoes_mudanca']:
            if column_type(table_name, 'projeto_id') != 'TEXT':
                return True
        return False

    if needs_project_rebuild():
        cursor.execute('DROP TABLE IF EXISTS solicitacoes_mudanca')
        cursor.execute('DROP TABLE IF EXISTS licoes')
        cursor.execute('DROP TABLE IF EXISTS pendencias')
        cursor.execute('DROP TABLE IF EXISTS riscos')
        cursor.execute('DROP TABLE IF EXISTS tarefas')
        cursor.execute('DROP TABLE IF EXISTS projetos')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS projetos (
            id TEXT PRIMARY KEY,
            empresa TEXT NOT NULL,
            nome_projeto TEXT NOT NULL,
            inicio_linha_base TEXT,
            fim_linha_base TEXT,
            inicio_previsto TEXT,
            termino_previsto TEXT,
            inicio_real TEXT,
            termino_real TEXT,
            predecessoras TEXT,
            sucessoras TEXT,
            responsavel_codigo TEXT NOT NULL,
            percentual_conclusao INTEGER NOT NULL DEFAULT 0
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tarefas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            projeto_id TEXT NOT NULL,
            nome_tarefa TEXT NOT NULL,
            inicio_linha_base TEXT,
            fim_linha_base TEXT,
            inicio_previsto TEXT,
            termino_previsto TEXT,
            inicio_real TEXT,
            termino_real TEXT,
            percentual_conclusao INTEGER NOT NULL DEFAULT 0,
            status TEXT NOT NULL DEFAULT 'A Fazer',
            responsavel_usuario_codigo TEXT
        )
    ''')

    # notas relacionadas ao projeto: riscos, pendencias, licoes, solicitacoes_mudanca
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS riscos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            projeto_id TEXT NOT NULL,
            titulo TEXT NOT NULL,
            descricao TEXT,
            criado_em TEXT
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS pendencias (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            projeto_id TEXT NOT NULL,
            titulo TEXT NOT NULL,
            descricao TEXT,
            criado_em TEXT
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS licoes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            projeto_id TEXT NOT NULL,
            titulo TEXT NOT NULL,
            descricao TEXT,
            criado_em TEXT
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS solicitacoes_mudanca (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            projeto_id TEXT NOT NULL,
            titulo TEXT NOT NULL,
            descricao TEXT,
            criado_em TEXT
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS arquivos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            projeto_id TEXT NOT NULL,
            nome_original TEXT NOT NULL,
            nome_arquivo TEXT NOT NULL,
            tamanho INTEGER,
            criado_em TEXT
        )
    ''')

    conn.commit()
    conn.close()


def gerar_codigo_usuario(length=8):
    alphabet = string.ascii_letters + string.digits
    return ''.join(secrets.choice(alphabet) for _ in range(length))


def gerar_id_projeto(length=36):
    alphabet = string.ascii_letters + string.digits
    return ''.join(secrets.choice(alphabet) for _ in range(length))


def inserir_usuario(empresa, nome, email, senha, codigo=None):
    if codigo is None:
        codigo = gerar_codigo_usuario()
        while buscar_usuario_por_codigo(codigo) is not None:
            codigo = gerar_codigo_usuario()

    conn = connect('banco.db')
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO usuarios (empresa, nome, email, senha, codigo)
        VALUES (?, ?, ?, ?, ?)
    ''', (empresa, nome, email, senha, codigo))
    conn.commit()
    conn.close()
    return codigo


def buscar_usuarios(empresa=None):
    conn = connect('banco.db')
    cursor = conn.cursor()
    if empresa:
        cursor.execute('SELECT id, empresa, nome, email, codigo FROM usuarios WHERE empresa = ?', (empresa,))
    else:
        cursor.execute('SELECT id, empresa, nome, email, codigo FROM usuarios')
    rows = cursor.fetchall()
    conn.close()
    return [
        {
            'id': row[0],
            'empresa': row[1],
            'nome': row[2],
            'email': row[3],
            'codigo': row[4],
        }
        for row in rows
    ]


def buscar_usuario_por_id(usuario_id):
    conn = connect('banco.db')
    cursor = conn.cursor()
    cursor.execute('SELECT id, empresa, nome, email, codigo FROM usuarios WHERE id = ?', (usuario_id,))
    row = cursor.fetchone()
    conn.close()
    if not row:
        return None
    return {
        'id': row[0],
        'empresa': row[1],
        'nome': row[2],
        'email': row[3],
        'codigo': row[4],
    }


def buscar_usuario_por_email(email):
    conn = connect('banco.db')
    cursor = conn.cursor()
    cursor.execute('SELECT id, empresa, nome, email, codigo, senha FROM usuarios WHERE email = ?', (email,))
    row = cursor.fetchone()
    conn.close()
    if not row:
        return None
    return {
        'id': row[0],
        'empresa': row[1],
        'nome': row[2],
        'email': row[3],
        'codigo': row[4],
        'senha': row[5],
    }


def buscar_usuario_por_codigo(codigo):
    conn = connect('banco.db')
    cursor = conn.cursor()
    cursor.execute('SELECT id, empresa, nome, email, codigo, senha FROM usuarios WHERE codigo = ?', (codigo,))
    row = cursor.fetchone()
    conn.close()
    if not row:
        return None
    return {
        'id': row[0],
        'empresa': row[1],
        'nome': row[2],
        'email': row[3],
        'codigo': row[4],
        'senha': row[5],
    }


def validar_credenciais(email, senha):
    user = buscar_usuario_por_email(email)
    if not user:
        return None
    # simplistic check (plain text)
    return user if user.get('senha') == senha else None


def atualizar_usuario(usuario_id, empresa=None, nome=None, email=None, senha=None):
    fields = []
    params = []

    if empresa is not None:
        fields.append('empresa = ?')
        params.append(empresa)
    if nome is not None:
        fields.append('nome = ?')
        params.append(nome)
    if email is not None:
        fields.append('email = ?')
        params.append(email)
    if senha is not None:
        fields.append('senha = ?')
        params.append(senha)

    if not fields:
        return buscar_usuario_por_id(usuario_id)

    params.append(usuario_id)
    conn = connect('banco.db')
    cursor = conn.cursor()
    cursor.execute(f'UPDATE usuarios SET {", ".join(fields)} WHERE id = ?', params)
    conn.commit()
    conn.close()
    return buscar_usuario_por_id(usuario_id)


def deletar_usuario(usuario_id):
    conn = connect('banco.db')
    cursor = conn.cursor()
    cursor.execute('DELETE FROM usuarios WHERE id = ?', (usuario_id,))
    conn.commit()
    conn.close()


def buscar_projetos(empresa=None):
    conn = connect('banco.db')
    cursor = conn.cursor()
    if empresa:
        cursor.execute('''
            SELECT id, empresa, nome_projeto, inicio_linha_base, fim_linha_base,
                   inicio_previsto, termino_previsto, inicio_real, termino_real,
                   predecessoras, sucessoras, responsavel_codigo, percentual_conclusao
            FROM projetos
            WHERE empresa = ?
        ''', (empresa,))
    else:
        cursor.execute('''
            SELECT id, empresa, nome_projeto, inicio_linha_base, fim_linha_base,
                   inicio_previsto, termino_previsto, inicio_real, termino_real,
                   predecessoras, sucessoras, responsavel_codigo, percentual_conclusao
            FROM projetos
        ''')
    rows = cursor.fetchall()
    conn.close()
    return [
        {
            'id': row[0],
            'empresa': row[1],
            'nome_projeto': row[2],
            'inicio_linha_base': row[3],
            'fim_linha_base': row[4],
            'inicio_previsto': row[5],
            'termino_previsto': row[6],
            'inicio_real': row[7],
            'termino_real': row[8],
            'predecessoras': row[9],
            'sucessoras': row[10],
            'responsavel_codigo': row[11],
            'percentual_conclusao': row[12],
        }
        for row in rows
    ]


def buscar_projeto_por_id(projeto_id):
    conn = connect('banco.db')
    cursor = conn.cursor()
    cursor.execute('''
        SELECT id, empresa, nome_projeto, inicio_linha_base, fim_linha_base,
               inicio_previsto, termino_previsto, inicio_real, termino_real,
               predecessoras, sucessoras, responsavel_codigo, percentual_conclusao
        FROM projetos
        WHERE id = ?
    ''', (projeto_id,))
    row = cursor.fetchone()
    conn.close()
    if not row:
        return None
    return {
        'id': row[0],
        'empresa': row[1],
        'nome_projeto': row[2],
        'inicio_linha_base': row[3],
        'fim_linha_base': row[4],
        'inicio_previsto': row[5],
        'termino_previsto': row[6],
        'inicio_real': row[7],
        'termino_real': row[8],
        'predecessoras': row[9],
        'sucessoras': row[10],
        'responsavel_codigo': row[11],
        'percentual_conclusao': row[12],
    }


def inserir_projeto(
    empresa,
    nome_projeto,
    inicio_linha_base=None,
    fim_linha_base=None,
    inicio_previsto=None,
    termino_previsto=None,
    inicio_real=None,
    termino_real=None,
    predecessoras=None,
    sucessoras=None,
    responsavel_codigo=None,
    percentual_conclusao=0,
):
    conn = connect('banco.db')
    cursor = conn.cursor()
    projeto_id = gerar_id_projeto()
    conn = connect('banco.db')
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO projetos (
            id, empresa, nome_projeto, inicio_linha_base, fim_linha_base,
            inicio_previsto, termino_previsto, inicio_real, termino_real,
            predecessoras, sucessoras, responsavel_codigo, percentual_conclusao
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        projeto_id,
        empresa,
        nome_projeto,
        inicio_linha_base,
        fim_linha_base,
        inicio_previsto,
        termino_previsto,
        inicio_real,
        termino_real,
        predecessoras,
        sucessoras,
        responsavel_codigo,
        percentual_conclusao,
    ))
    conn.commit()
    conn.close()
    return projeto_id


def atualizar_projeto(
    projeto_id,
    empresa=None,
    nome_projeto=None,
    inicio_linha_base=None,
    fim_linha_base=None,
    inicio_previsto=None,
    termino_previsto=None,
    inicio_real=None,
    termino_real=None,
    predecessoras=None,
    sucessoras=None,
    responsavel_codigo=None,
    percentual_conclusao=None,
):
    fields = []
    params = []

    if empresa is not None:
        fields.append('empresa = ?')
        params.append(empresa)
    if nome_projeto is not None:
        fields.append('nome_projeto = ?')
        params.append(nome_projeto)
    if inicio_linha_base is not None:
        fields.append('inicio_linha_base = ?')
        params.append(inicio_linha_base)
    if fim_linha_base is not None:
        fields.append('fim_linha_base = ?')
        params.append(fim_linha_base)
    if inicio_previsto is not None:
        fields.append('inicio_previsto = ?')
        params.append(inicio_previsto)
    if termino_previsto is not None:
        fields.append('termino_previsto = ?')
        params.append(termino_previsto)
    if inicio_real is not None:
        fields.append('inicio_real = ?')
        params.append(inicio_real)
    if termino_real is not None:
        fields.append('termino_real = ?')
        params.append(termino_real)
    if predecessoras is not None:
        fields.append('predecessoras = ?')
        params.append(predecessoras)
    if sucessoras is not None:
        fields.append('sucessoras = ?')
        params.append(sucessoras)
    if responsavel_codigo is not None:
        fields.append('responsavel_codigo = ?')
        params.append(responsavel_codigo)
    if percentual_conclusao is not None:
        fields.append('percentual_conclusao = ?')
        params.append(percentual_conclusao)

    if not fields:
        return buscar_projeto_por_id(projeto_id)

    params.append(projeto_id)
    conn = connect('banco.db')
    cursor = conn.cursor()
    cursor.execute(f'UPDATE projetos SET {", ".join(fields)} WHERE id = ?', params)
    conn.commit()
    conn.close()
    return buscar_projeto_por_id(projeto_id)


def deletar_projeto(projeto_id):
    conn = connect('banco.db')
    cursor = conn.cursor()
    cursor.execute('DELETE FROM projetos WHERE id = ?', (projeto_id,))
    conn.commit()
    conn.close()


def buscar_tarefas(projeto_id=None):
    conn = connect('banco.db')
    cursor = conn.cursor()
    if projeto_id is not None:
        cursor.execute('''
            SELECT id, projeto_id, nome_tarefa, inicio_linha_base, fim_linha_base,
                   inicio_previsto, termino_previsto, inicio_real, termino_real,
                   percentual_conclusao, status, responsavel_usuario_codigo
            FROM tarefas
            WHERE projeto_id = ?
            ORDER BY id
        ''', (projeto_id,))
    else:
        cursor.execute('''
            SELECT id, projeto_id, nome_tarefa, inicio_linha_base, fim_linha_base,
                   inicio_previsto, termino_previsto, inicio_real, termino_real,
                   percentual_conclusao, status, responsavel_usuario_codigo
            FROM tarefas
            ORDER BY projeto_id, id
        ''')
    rows = cursor.fetchall()
    conn.close()
    return [
        {
            'id': row[0],
            'projeto_id': row[1],
            'nome_tarefa': row[2],
            'inicio_linha_base': row[3],
            'fim_linha_base': row[4],
            'inicio_previsto': row[5],
            'termino_previsto': row[6],
            'inicio_real': row[7],
            'termino_real': row[8],
            'percentual_conclusao': row[9],
            'status': row[10],
            'responsavel_usuario_codigo': row[11],
        }
        for row in rows
    ]


def buscar_tarefa_por_id(tarefa_id):
    conn = connect('banco.db')
    cursor = conn.cursor()
    cursor.execute('''
        SELECT id, projeto_id, nome_tarefa, inicio_linha_base, fim_linha_base,
               inicio_previsto, termino_previsto, inicio_real, termino_real,
               percentual_conclusao, status, responsavel_usuario_codigo
        FROM tarefas
        WHERE id = ?
    ''', (tarefa_id,))
    row = cursor.fetchone()
    conn.close()
    if not row:
        return None
    return {
        'id': row[0],
        'projeto_id': row[1],
        'nome_tarefa': row[2],
        'inicio_linha_base': row[3],
        'fim_linha_base': row[4],
        'inicio_previsto': row[5],
        'termino_previsto': row[6],
        'inicio_real': row[7],
        'termino_real': row[8],
        'percentual_conclusao': row[9],
        'status': row[10],
        'responsavel_usuario_codigo': row[11],
    }


def recalcular_percentual_projeto(projeto_id):
    conn = connect('banco.db')
    cursor = conn.cursor()
    cursor.execute('SELECT percentual_conclusao FROM tarefas WHERE projeto_id = ?', (projeto_id,))
    rows = cursor.fetchall()
    if not rows:
        percentual = 0
    else:
        valores = [row[0] or 0 for row in rows]
        percentual = round(sum(valores) / len(valores))
    cursor.execute('UPDATE projetos SET percentual_conclusao = ? WHERE id = ?', (percentual, projeto_id))
    conn.commit()
    conn.close()
    return percentual


def inserir_tarefa(
    projeto_id,
    nome_tarefa,
    inicio_linha_base=None,
    fim_linha_base=None,
    inicio_previsto=None,
    termino_previsto=None,
    inicio_real=None,
    termino_real=None,
    percentual_conclusao=0,
    status='A Fazer',
    responsavel_usuario_codigo=None,
):
    conn = connect('banco.db')
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO tarefas (
            projeto_id, nome_tarefa, inicio_linha_base, fim_linha_base,
            inicio_previsto, termino_previsto, inicio_real, termino_real,
            percentual_conclusao, status, responsavel_usuario_codigo
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        projeto_id,
        nome_tarefa,
        inicio_linha_base,
        fim_linha_base,
        inicio_previsto,
        termino_previsto,
        inicio_real,
        termino_real,
        percentual_conclusao,
        status,
        responsavel_usuario_codigo,
    ))
    conn.commit()
    tarefa_id = cursor.lastrowid
    conn.close()
    recalcular_percentual_projeto(projeto_id)
    return tarefa_id


def atualizar_tarefa(
    tarefa_id,
    nome_tarefa=None,
    inicio_linha_base=None,
    fim_linha_base=None,
    inicio_previsto=None,
    termino_previsto=None,
    inicio_real=None,
    termino_real=None,
    percentual_conclusao=None,
    status=None,
    responsavel_usuario_codigo=None,
):
    fields = []
    params = []

    if nome_tarefa is not None:
        fields.append('nome_tarefa = ?')
        params.append(nome_tarefa)
    if inicio_linha_base is not None:
        fields.append('inicio_linha_base = ?')
        params.append(inicio_linha_base)
    if fim_linha_base is not None:
        fields.append('fim_linha_base = ?')
        params.append(fim_linha_base)
    if inicio_previsto is not None:
        fields.append('inicio_previsto = ?')
        params.append(inicio_previsto)
    if termino_previsto is not None:
        fields.append('termino_previsto = ?')
        params.append(termino_previsto)
    if inicio_real is not None:
        fields.append('inicio_real = ?')
        params.append(inicio_real)
    if termino_real is not None:
        fields.append('termino_real = ?')
        params.append(termino_real)
    if percentual_conclusao is not None:
        fields.append('percentual_conclusao = ?')
        params.append(percentual_conclusao)
    if status is not None:
        fields.append('status = ?')
        params.append(status)
    if responsavel_usuario_codigo is not None:
        fields.append('responsavel_usuario_codigo = ?')
        params.append(responsavel_usuario_codigo)

    if not fields:
        tarefa = buscar_tarefa_por_id(tarefa_id)
        return tarefa

    params.append(tarefa_id)
    conn = connect('banco.db')
    cursor = conn.cursor()
    cursor.execute(f'UPDATE tarefas SET {", ".join(fields)} WHERE id = ?', params)
    conn.commit()
    cursor.execute('SELECT projeto_id FROM tarefas WHERE id = ?', (tarefa_id,))
    projeto_id = cursor.fetchone()[0]
    conn.close()
    recalcular_percentual_projeto(projeto_id)
    return buscar_tarefa_por_id(tarefa_id)


def deletar_tarefa(tarefa_id):
    conn = connect('banco.db')
    cursor = conn.cursor()
    cursor.execute('SELECT projeto_id FROM tarefas WHERE id = ?', (tarefa_id,))
    row = cursor.fetchone()
    if row:
        projeto_id = row[0]
        cursor.execute('DELETE FROM tarefas WHERE id = ?', (tarefa_id,))
        conn.commit()
        conn.close()
        recalcular_percentual_projeto(projeto_id)
    else:
        conn.close()


# notas: riscos, pendencias, licoes, solicitacoes_mudanca

def inserir_risco(projeto_id, titulo, descricao=None):
    from datetime import date
    conn = connect('banco.db')
    cursor = conn.cursor()
    cursor.execute('INSERT INTO riscos (projeto_id, titulo, descricao, criado_em) VALUES (?, ?, ?, ?)',
                   (projeto_id, titulo, descricao, date.today().isoformat()))
    conn.commit()
    rid = cursor.lastrowid
    conn.close()
    return rid


def buscar_riscos(projeto_id):
    conn = connect('banco.db')
    cursor = conn.cursor()
    cursor.execute('SELECT id, titulo, descricao, criado_em FROM riscos WHERE projeto_id = ?', (projeto_id,))
    rows = cursor.fetchall()
    conn.close()
    return [{'id': r[0], 'titulo': r[1], 'descricao': r[2], 'criado_em': r[3]} for r in rows]


def inserir_pendencia(projeto_id, titulo, descricao=None):
    from datetime import date
    conn = connect('banco.db')
    cursor = conn.cursor()
    cursor.execute('INSERT INTO pendencias (projeto_id, titulo, descricao, criado_em) VALUES (?, ?, ?, ?)',
                   (projeto_id, titulo, descricao, date.today().isoformat()))
    conn.commit()
    pid = cursor.lastrowid
    conn.close()
    return pid


def buscar_pendencias(projeto_id):
    conn = connect('banco.db')
    cursor = conn.cursor()
    cursor.execute('SELECT id, titulo, descricao, criado_em FROM pendencias WHERE projeto_id = ?', (projeto_id,))
    rows = cursor.fetchall()
    conn.close()
    return [{'id': r[0], 'titulo': r[1], 'descricao': r[2], 'criado_em': r[3]} for r in rows]


def inserir_licao(projeto_id, titulo, descricao=None):
    from datetime import date
    conn = connect('banco.db')
    cursor = conn.cursor()
    cursor.execute('INSERT INTO licoes (projeto_id, titulo, descricao, criado_em) VALUES (?, ?, ?, ?)',
                   (projeto_id, titulo, descricao, date.today().isoformat()))
    conn.commit()
    lid = cursor.lastrowid
    conn.close()
    return lid


def buscar_licoes(projeto_id):
    conn = connect('banco.db')
    cursor = conn.cursor()
    cursor.execute('SELECT id, titulo, descricao, criado_em FROM licoes WHERE projeto_id = ?', (projeto_id,))
    rows = cursor.fetchall()
    conn.close()
    return [{'id': r[0], 'titulo': r[1], 'descricao': r[2], 'criado_em': r[3]} for r in rows]


def inserir_solicitacao_mudanca(projeto_id, titulo, descricao=None):
    from datetime import date
    conn = connect('banco.db')
    cursor = conn.cursor()
    cursor.execute('INSERT INTO solicitacoes_mudanca (projeto_id, titulo, descricao, criado_em) VALUES (?, ?, ?, ?)',
                   (projeto_id, titulo, descricao, date.today().isoformat()))
    conn.commit()
    sid = cursor.lastrowid
    conn.close()
    return sid


def buscar_solicitacoes_mudanca(projeto_id):
    conn = connect('banco.db')
    cursor = conn.cursor()
    cursor.execute('SELECT id, titulo, descricao, criado_em FROM solicitacoes_mudanca WHERE projeto_id = ?', (projeto_id,))
    rows = cursor.fetchall()
    conn.close()
    return [{'id': r[0], 'titulo': r[1], 'descricao': r[2], 'criado_em': r[3]} for r in rows]


# --- CRUD completo para notas ---

def _atualizar_nota(tabela, nota_id, titulo, descricao):
    allowed = ('riscos', 'pendencias', 'licoes', 'solicitacoes_mudanca')
    if tabela not in allowed:
        raise ValueError('tabela inválida')
    fields, params = [], []
    if titulo is not None:
        fields.append('titulo = ?')
        params.append(titulo)
    if descricao is not None:
        fields.append('descricao = ?')
        params.append(descricao)
    if not fields:
        return
    params.append(nota_id)
    conn = connect('banco.db')
    cursor = conn.cursor()
    cursor.execute(f'UPDATE {tabela} SET {", ".join(fields)} WHERE id = ?', params)
    conn.commit()
    conn.close()


def _deletar_nota(tabela, nota_id):
    allowed = ('riscos', 'pendencias', 'licoes', 'solicitacoes_mudanca')
    if tabela not in allowed:
        raise ValueError('tabela inválida')
    conn = connect('banco.db')
    cursor = conn.cursor()
    cursor.execute(f'DELETE FROM {tabela} WHERE id = ?', (nota_id,))
    conn.commit()
    conn.close()


def atualizar_risco(risco_id, titulo=None, descricao=None):
    _atualizar_nota('riscos', risco_id, titulo, descricao)


def deletar_risco(risco_id):
    _deletar_nota('riscos', risco_id)


def atualizar_pendencia(pendencia_id, titulo=None, descricao=None):
    _atualizar_nota('pendencias', pendencia_id, titulo, descricao)


def deletar_pendencia(pendencia_id):
    _deletar_nota('pendencias', pendencia_id)


def atualizar_licao(licao_id, titulo=None, descricao=None):
    _atualizar_nota('licoes', licao_id, titulo, descricao)


def deletar_licao(licao_id):
    _deletar_nota('licoes', licao_id)


def atualizar_solicitacao_mudanca(sid, titulo=None, descricao=None):
    _atualizar_nota('solicitacoes_mudanca', sid, titulo, descricao)


def deletar_solicitacao_mudanca(sid):
    _deletar_nota('solicitacoes_mudanca', sid)


# --- Arquivos anexados ---

def inserir_arquivo(projeto_id, nome_original, nome_arquivo, tamanho=None):
    from datetime import date
    conn = connect('banco.db')
    cursor = conn.cursor()
    cursor.execute(
        'INSERT INTO arquivos (projeto_id, nome_original, nome_arquivo, tamanho, criado_em) VALUES (?, ?, ?, ?, ?)',
        (projeto_id, nome_original, nome_arquivo, tamanho, date.today().isoformat())
    )
    conn.commit()
    arquivo_id = cursor.lastrowid
    conn.close()
    return arquivo_id


def buscar_arquivos(projeto_id):
    conn = connect('banco.db')
    cursor = conn.cursor()
    cursor.execute(
        'SELECT id, projeto_id, nome_original, nome_arquivo, tamanho, criado_em FROM arquivos WHERE projeto_id = ? ORDER BY criado_em DESC',
        (projeto_id,)
    )
    rows = cursor.fetchall()
    conn.close()
    return [
        {'id': r[0], 'projeto_id': r[1], 'nome_original': r[2], 'nome_arquivo': r[3], 'tamanho': r[4], 'criado_em': r[5]}
        for r in rows
    ]


def buscar_arquivo_por_id(arquivo_id):
    conn = connect('banco.db')
    cursor = conn.cursor()
    cursor.execute(
        'SELECT id, projeto_id, nome_original, nome_arquivo, tamanho, criado_em FROM arquivos WHERE id = ?',
        (arquivo_id,)
    )
    row = cursor.fetchone()
    conn.close()
    if not row:
        return None
    return {'id': row[0], 'projeto_id': row[1], 'nome_original': row[2], 'nome_arquivo': row[3], 'tamanho': row[4], 'criado_em': row[5]}


def deletar_arquivo_db(arquivo_id):
    conn = connect('banco.db')
    cursor = conn.cursor()
    cursor.execute('DELETE FROM arquivos WHERE id = ?', (arquivo_id,))
    conn.commit()
    conn.close()


def buscar_usuarios_por_empresa(empresa):
    conn = connect('banco.db')
    cursor = conn.cursor()
    cursor.execute('SELECT id, empresa, nome, email, codigo FROM usuarios WHERE empresa = ? ORDER BY nome', (empresa,))
    rows = cursor.fetchall()
    conn.close()
    return [
        {'id': r[0], 'empresa': r[1], 'nome': r[2], 'email': r[3], 'codigo': r[4]}
        for r in rows
    ]


def buscar_projetos_por_usuario(responsavel_codigo):
    """Busca todos os projetos onde o usuário é o responsável"""
    conn = connect('banco.db')
    cursor = conn.cursor()
    cursor.execute('''
        SELECT id, empresa, nome_projeto, inicio_linha_base, fim_linha_base,
               inicio_previsto, termino_previsto, inicio_real, termino_real,
               predecessoras, sucessoras, responsavel_codigo, percentual_conclusao
        FROM projetos
        WHERE responsavel_codigo = ?
        ORDER BY nome_projeto
    ''', (responsavel_codigo,))
    rows = cursor.fetchall()
    conn.close()
    return [
        {
            'id': row[0],
            'empresa': row[1],
            'nome_projeto': row[2],
            'inicio_linha_base': row[3],
            'fim_linha_base': row[4],
            'inicio_previsto': row[5],
            'termino_previsto': row[6],
            'inicio_real': row[7],
            'termino_real': row[8],
            'predecessoras': row[9],
            'sucessoras': row[10],
            'responsavel_codigo': row[11],
            'percentual_conclusao': row[12],
        }
        for row in rows
    ]

