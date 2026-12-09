# -*- coding: utf-8 -*-
"""ASTRAL (projeto 28) — programa de mapa astral do doug. Abre como PROGRAMA do Windows (janela própria), na base comum _NUCLEO_ROBOS.
Escrito por Claude em 18/11/2026 (infraestrutura). Telas: TELAS_V2\\NAVEGACAO.md.
Uso:  ASTRAL.bat   |   python main.py --sem-janela   (só o servidor, para testes: http://127.0.0.1:47873/)"""
import os
import sys
import threading

AQUI = os.path.dirname(os.path.abspath(__file__))
NUCLEO = os.path.abspath(os.path.join(AQUI, '..', '..', '_COMUM', '_NUCLEO_ROBOS'))
sys.path.insert(0, NUCLEO)
sys.path.insert(0, AQUI)
from nucleo_app import Programa, preparar_saida_sem_console, ja_aberto, janela_edge  # noqa: E402
from astral.app_api import Astral  # noqa: E402

PORTA = int(os.environ.get('ASTRAL_PORTA', '47873'))
ACOES_SO_NO_PC = {'abrir_manual', 'enviar_cmp19', 'celular_info'}      # pelo celular (porta de rede) voltam 403


class ProgramaAstral(Programa):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        if os.environ.get('ASTRAL_DADOS'):      # só para testes isolados (não suja os dados reais)
            self.dados = os.environ['ASTRAL_DADOS']
            os.makedirs(self.dados, exist_ok=True)
        self.astral = Astral(self.dados, self.gep)

    def criar_servidor(self):
        srv = super().criar_servidor()
        if '--celular' in sys.argv or os.environ.get('PROGRAMA_CELULAR') == '1':        # 06/12: acesso pelo celular na rede de casa, com PIN (peça comum _COMUM\CELULAR)
            self._remoto = threading.local()
            srv.RequestHandlerClass = self._pedido_astral(srv.RequestHandlerClass)
            sys.path.insert(0, os.path.abspath(os.path.join(AQUI, '..', '..', '_COMUM', 'CELULAR')))
            import celular as CEL
            self.celular = CEL.ligar(srv, self.nome, self.dados, self.porta)
        return srv

    def _pedido_astral(self, base):
        """marca, em cada pedido, se veio de fora do PC (celular), para as ações ACOES_SO_NO_PC voltarem 403 por esse caminho."""
        prog = self

        class PedidoAstral(base):
            def do_POST(self):
                prog._remoto.fora = self.client_address[0] not in ('127.0.0.1', '::1')
                super().do_POST()
        return PedidoAstral

    def _celular_info(self):
        """painel "Usar no celular" (Ajuda, só no PC): QR, endereço e PIN da vez. O acesso em si é o INICIAR_CELULAR.bat (peça comum _COMUM/CELULAR)."""
        sys.path.insert(0, os.path.abspath(os.path.join(AQUI, '..', '..', '_COMUM', 'CELULAR')))
        import painel
        return painel.info(self.dados, self.porta)

    def api(self, rota, d):
        A = self.astral
        if rota == '/api/astral/acao' and d.get('acao') in ACOES_SO_NO_PC:
            if getattr(getattr(self, '_remoto', None), 'fora', False):
                raise PermissionError('Esta ação fica no PC.')
            if d.get('acao') == 'celular_info':
                return self._celular_info()
        if rota == '/api/astral/aba':
            return A.aba(str(d.get('aba', 'inicio')), d.get('pessoa'), d.get('extra') or {})
        if rota == '/api/astral/acao':
            ac = d.get('acao')
            if ac == 'backup_v38':
                from astral.backup_v38 import dispatch
                return dispatch(A,d)
            if ac in ('laboratorio_v35','laboratorio_v36'):
                from astral.api_web import _despachar
                return _despachar(A,rota,d)
            if ac == 'laboratorio_lista':
                return [{'id': p['id'], 'nome': p['nome']} for p in A.pessoas()]
            if ac == "laboratorio_v34":
                from astral.laboratorio_v34 import despachar
                return despachar(A,d)
            if ac in ('laboratorio_v33', 'diario_v33'):
                from astral.laboratorio_v33 import despachar
                return despachar(A,d)
            if ac == 'laboratorio_v32':
                from astral.laboratorio_v32 import despachar
                return despachar(A,d)
            if ac == 'laboratorio_v3':
                from astral.laboratorio_v3 import calc
                p = A.pessoa(d.get('pessoa'))
                if p is None: raise ValueError('Cadastre uma pessoa primeiro.')
                return calc(A.mapa(p), d.get('n', 5))
            if ac == 'salvar_pessoa':
                p = A.salvar_pessoa(d.get('dados') or {})
                return {'pessoa': p['id']}
            if ac == 'apagar_pessoa':
                return {'codigo': A.apagar_pessoa(d['id'])}
            if ac == 'calcular_dia_hora':
                p = A.pessoa(d.get('pessoa'))
                if p is None:
                    raise ValueError('Cadastre uma pessoa primeiro.')
                return A.acao_dia_hora(p, d.get('dados') or {})
            if ac == 'perguntar':             # 06/12: pergunta livre (quando conheço alguém novo? melhor dia para investir? devo viajar dia 20?)
                p = A.pessoa(d.get('pessoa'))
                if p is None:
                    raise ValueError('Cadastre uma pessoa primeiro.')
                return A.acao_perguntar(p, d.get('dados') or {})
            if ac == 'abrir_manual':          # 01/12: manual em documento, arquivo fixo ao lado do programa
                caminho = os.path.abspath(os.path.join(AQUI, '..', 'MANUAL_ASTRAL.docx'))
                if not os.path.exists(caminho):
                    raise ValueError('O manual ainda não foi gerado.')
                os.startfile(caminho)                          # só no Windows
                return {'ok': True, 'arquivo': caminho}
            if ac == 'enviar_cmp19':          # V5 (21/11): entrega a faixa à agenda única do CMP (19) por arquivo de troca
                return {'arquivo': A.enviar_cmp19(str(d['id']))}
            if ac == 'frase':
                return {'peso': A.acao_frase(str(d['fid']), bool(d['bom']))}
            if ac == 'gravar_retorno':
                return A.acao_retorno(d['id'], d.get('respostas') or [])
            if ac == 'desfazer_retorno':
                return {'desfeito': A.desfazer_retorno()}
            if ac == 'salvar_config':
                return {'config': A.salvar_config(d.get('dados') or {})}
            if ac == 'exportar':
                p = A.pessoa(d.get('pessoa'))
                if p is None:
                    raise ValueError('Cadastre uma pessoa primeiro.')
                pasta, arqs = A.exportar(p, d.get('dados') or {}, self.saida)
                return {'pasta': pasta, 'arquivos': arqs, 'pulados': getattr(A, 'ultimos_pulados', [])}
            # 22/11: aulas e exercícios (pedido do doug)
            if ac in ('aula_passo', 'aula_quiz', 'aula_foco', 'ex_proximo', 'ex_responder', 'ex_placar'):
                p = A.pessoa(d.get('pessoa'))
                if p is None:
                    raise ValueError('Cadastre uma pessoa primeiro.')
                dd = d.get('dados') or {}
                if ac == 'aula_passo':
                    return A.aula_passo(p['id'], str(d.get('licao')), d.get('passo'), bool(d.get('feito', True)))
                if ac == 'aula_quiz':
                    return A.aula_quiz(p, str(d.get('licao')), d.get('respostas') or [])
                if ac == 'aula_foco':
                    return A.aula_foco(p['id'], dd)
                if ac == 'ex_proximo':
                    return A.ex_proximo(p['id'], d.get('tipo') or None)
                if ac == 'ex_responder':
                    return A.ex_responder(p['id'], d.get('token') or {}, d.get('escolha'), d.get('ms') or 0)
                return A.ex_placar(p['id'])
            raise ValueError('ação desconhecida: ' + str(ac))
        return super().api(rota, d)


if __name__ == '__main__':
    preparar_saida_sem_console('astral')
    try:  # semeia a estrutura do grafo (regras, fórmulas, receitas) uma vez, antes de a janela abrir
        from astral.gep_astral import Aprendizado
        Aprendizado().fechar()
    except Exception as _e:
        print('aviso: grafo GEP não semeado:', _e, flush=True)
    if ja_aberto(PORTA, 'astral') and '--celular' in sys.argv:
        print('O ASTRAL já está aberto sem o acesso do celular. Feche-o e abra de novo por INICIAR_CELULAR.bat.', flush=True)
        sys.exit(1)
    if ja_aberto(PORTA, 'astral') and '--sem-janela' not in sys.argv:
        janela_edge(f'http://127.0.0.1:{PORTA}/', 'astral')
        sys.exit(0)
    ProgramaAstral('astral', 'ASTRAL · Mapa Astral', AQUI, PORTA, versao='1.0').rodar(sem_janela='--sem-janela' in sys.argv)
