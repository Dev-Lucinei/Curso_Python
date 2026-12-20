"""Cobertura de projects/app.py: rotas HTML, API JSON, progresso, conquistas,
rota legada, filtros Jinja e errorhandlers.

Estratégia: managers/executor mockados (fixture ``env``) + render_template
capturado para assertar contexto sem depender dos templates; um bloco final
exercita os templates reais com os dados do conftest. progress_mgr e
achievement_mgr são SEMPRE mockados (autouse) para não escrever no
projects/data/user_progress.json real.
"""

import copy
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from werkzeug.exceptions import InternalServerError, NotFound

from projects import app as app_module

COURSE = {
    "id": "c1",
    "name": "Curso Um",
    "short_description": "Desc",
    "level": "Básico",
    "duration": "10 horas",
    "lessons_file": "basic/lessons.json",
    "exercises_file": "basic/exercises.json",
}
LESSONS = [
    {"id": "l1", "title": "Lição 1", "description": "d1", "content": "<p>c1</p>", "order": 1},
    {"id": "l2", "title": "Lição 2", "description": "d2", "content": "<p>c2</p>", "order": 2},
]
EXERCISES = [
    {"id": "ex1", "lesson_id": "l1", "level": "básico", "title": "Ex 1", "test_code": "assert True"},
    {"id": "ex2", "lesson_id": "l1", "level": "básico", "title": "Ex 2", "test_code": ""},
    {"id": "ex3", "lesson_id": "l2", "level": "básico", "title": "Ex 3", "test_code": ""},
]


def _progress_mock():
    progress = MagicMock(name="progress_mgr")
    progress.mark_lesson_complete.return_value = {"course_id": "c1", "lessons": {}}
    progress.mark_exercise_attempt.return_value = {
        "exercises": {"ex1": {"attempts": 1, "successful_attempts": 1, "failed_attempts": 0}}
    }
    progress.mark_exercise_complete.return_value = {"course_id": "c1", "exercises": {}}
    progress.get_course_progress.return_value = {"lessons": {}, "exercises": {}}
    progress.get_course_statistics.return_value = {"percentage": 50}
    progress.get_all_statistics.return_value = {"total_lessons": 3}
    progress.get_unlocked_achievements.return_value = [{"id": "a1", "unlocked_at": "2026-01-01T00:00:00"}]
    return progress


def _achievement_mock():
    achievement = MagicMock(name="achievement_mgr")
    achievement.get_all_achievements.return_value = [
        {"id": "a1", "name": "Conquista 1"},
        {"id": "a2", "name": "Conquista 2"},
    ]
    achievement.check_new_achievements.return_value = []
    return achievement


@pytest.fixture(autouse=True)
def _sem_escrita_real(monkeypatch):
    """Nunca tocar progresso/conquistas reais, mesmo nos testes de template."""
    monkeypatch.setattr(app_module, "progress_mgr", _progress_mock())
    monkeypatch.setattr(app_module, "achievement_mgr", _achievement_mock())


@pytest.fixture
def env(monkeypatch):
    course = MagicMock(name="course_mgr")
    course.get_courses.side_effect = lambda: [copy.deepcopy(COURSE)]
    course.get_course_by_id.side_effect = lambda cid: copy.deepcopy(COURSE) if cid == "c1" else None
    lesson = MagicMock(name="lesson_mgr")
    lesson.load_lessons_from_file.side_effect = lambda path: copy.deepcopy(LESSONS)
    exercise = MagicMock(name="exercise_mgr")
    exercise.load_exercises_from_file.side_effect = lambda path: copy.deepcopy(EXERCISES)
    progress = _progress_mock()
    achievement = _achievement_mock()
    executor = MagicMock(name="execute_code")
    executor.return_value = {"returncode": 0, "stdout": "ok\n", "stderr": ""}

    rendered = []

    def fake_render(name, **ctx):
        rendered.append((name, ctx))
        return f"TEMPLATE:{name}"

    monkeypatch.setattr(app_module, "course_mgr", course)
    monkeypatch.setattr(app_module, "lesson_mgr", lesson)
    monkeypatch.setattr(app_module, "exercise_mgr", exercise)
    monkeypatch.setattr(app_module, "progress_mgr", progress)
    monkeypatch.setattr(app_module, "achievement_mgr", achievement)
    monkeypatch.setattr(app_module.code_executor, "execute_code", executor)
    monkeypatch.setattr(app_module, "render_template", fake_render)
    return SimpleNamespace(
        course=course,
        lesson=lesson,
        exercise=exercise,
        progress=progress,
        achievement=achievement,
        executor=executor,
        rendered=rendered,
    )


def set_course(env, course):
    env.course.get_course_by_id.side_effect = None
    env.course.get_course_by_id.return_value = course


def set_lessons(env, lessons):
    env.lesson.load_lessons_from_file.side_effect = None
    env.lesson.load_lessons_from_file.return_value = lessons


def set_exercises(env, exercises):
    env.exercise.load_exercises_from_file.side_effect = None
    env.exercise.load_exercises_from_file.return_value = exercises


def exec_result(returncode=0, stdout="", stderr="", error_type=None):
    result = {"returncode": returncode, "stdout": stdout, "stderr": stderr}
    if error_type:
        result["error_type"] = error_type
    return result


def last_ctx(env):
    return env.rendered[-1][1]


# ---------------------------------------------------------------- filtros


@pytest.mark.parametrize("valor", [None, "", 123, ["x"]])
def test_filtros_retornam_entrada_invalida_sem_alterar(valor):
    assert app_module.markdown_filter(valor) is valor
    assert app_module.plain_text_filter(valor) is valor


def test_filtro_markdown_converte():
    assert "Título" in app_module.markdown_filter("# Título")


def test_filtro_plain_text_preserva_texto():
    assert "linha1" in app_module.plain_text_filter("linha1\nlinha2")


def test_filtros_registrados_no_jinja():
    assert app_module.app.jinja_env.filters["markdown"] is app_module.markdown_filter
    assert app_module.app.jinja_env.filters["plain_text"] is app_module.plain_text_filter


# ---------------------------------------------------------------- páginas HTML


def test_home_com_cursos(client, env):
    resp = client.get("/")
    assert resp.status_code == 200
    assert env.rendered[-1][0] == "index.html"
    assert last_ctx(env)["courses"][0]["id"] == "c1"
    assert last_ctx(env)["title"] == "Bem-vindo"


@pytest.mark.parametrize("cursos", [[], None])
def test_home_sem_cursos(client, env, cursos):
    env.course.get_courses.side_effect = None
    env.course.get_courses.return_value = cursos
    assert client.get("/").status_code == 200
    assert last_ctx(env)["courses"] == []


def test_lista_cursos_pagina(client, env):
    assert client.get("/courses").status_code == 200
    assert env.rendered[-1][0] == "course_list.html"
    assert last_ctx(env)["title"] == "Cursos Disponíveis"


def test_detalhe_curso_com_licoes(client, env):
    assert client.get("/courses/c1").status_code == 200
    assert env.rendered[-1][0] == "course_detail.html"
    assert len(last_ctx(env)["lessons"]) == 2
    assert last_ctx(env)["title"] == "Curso Um"


def test_detalhe_curso_sem_lessons_file_e_sem_nome(client, env):
    set_course(env, {"id": "c1"})
    assert client.get("/courses/c1").status_code == 200
    assert last_ctx(env)["lessons"] == []
    assert last_ctx(env)["title"] == "Detalhes do Curso"


def test_detalhe_curso_nao_encontrado(client, env):
    resp = client.get("/courses/nope")
    assert resp.status_code == 404
    assert env.rendered[-1][0] == "404.html"


def test_roadmap_com_arquivos(client, env):
    assert client.get("/courses/c1/roadmap").status_code == 200
    assert env.rendered[-1][0] == "course_roadmap.html"
    assert len(last_ctx(env)["lessons"]) == 2
    assert len(last_ctx(env)["exercises"]) == 3
    assert last_ctx(env)["title"] == "Roadmap - Curso Um"


def test_roadmap_sem_arquivos_e_sem_nome(client, env):
    set_course(env, {"id": "c1"})
    assert client.get("/courses/c1/roadmap").status_code == 200
    assert last_ctx(env)["lessons"] == []
    assert last_ctx(env)["exercises"] == []
    assert last_ctx(env)["title"] == "Roadmap - Curso"


def test_roadmap_curso_nao_encontrado(client, env):
    assert client.get("/courses/nope/roadmap").status_code == 404


def test_editor_generico(client, env):
    assert client.get("/editor").status_code == 200
    assert env.rendered[-1][0] == "code_editor.html"
    assert last_ctx(env)["course"] is None
    assert last_ctx(env)["exercise"] is None


def test_pagina_conquistas(client, env):
    assert client.get("/achievements").status_code == 200
    assert env.rendered[-1][0] == "achievements.html"


# ---------------------------------------------------------------- página da lição


def test_licao_curso_nao_encontrado(client, env):
    assert client.get("/courses/nope/lessons/l1").status_code == 404


def test_licao_sem_lessons_file_500(client, env):
    set_course(env, {"id": "c1", "exercises_file": "basic/exercises.json"})
    resp = client.get("/courses/c1/lessons/l1")
    assert resp.status_code == 500
    assert env.rendered[-1][0] == "500.html"


def test_licao_nao_encontrada(client, env):
    assert client.get("/courses/c1/lessons/zzz").status_code == 404


def test_licao_com_proxima_e_exercicios_filtrados(client, env):
    set_exercises(
        env,
        [
            {"id": "ex1", "lesson_id": "l1", "level": "básico", "title": "ok"},
            {"id": "ex2", "lesson_id": "l2", "level": "básico", "title": "outra lição"},
            {"id": "ex3", "lesson_id": "l1", "level": "avançado", "title": "outro nível"},
            {"id": "ex4", "lesson_id": "l1", "level": "BÁSICO", "title": "ok2"},
        ],
    )
    assert client.get("/courses/c1/lessons/l1").status_code == 200
    ctx = last_ctx(env)
    assert [e["id"] for e in ctx["exercises"]] == ["ex1", "ex4"]
    assert ctx["next_lesson"]["id"] == "l2"
    assert ctx["title"] == "Lição 1"
    env.progress.mark_lesson_complete.assert_called_once_with("default", "c1", "l1")


def test_licao_ultima_sem_exercises_file(client, env):
    course = copy.deepcopy(COURSE)
    del course["exercises_file"]
    set_course(env, course)
    assert client.get("/courses/c1/lessons/l2").status_code == 200
    assert last_ctx(env)["next_lesson"] is None
    assert last_ctx(env)["exercises"] == []


def test_licao_curso_sem_level_aceita_qualquer_nivel(client, env):
    course = copy.deepcopy(COURSE)
    del course["level"]
    set_course(env, course)
    set_exercises(env, [{"id": "ex9", "lesson_id": "l1", "level": "avançado", "title": "x"}])
    assert client.get("/courses/c1/lessons/l1").status_code == 200
    assert [e["id"] for e in last_ctx(env)["exercises"]] == ["ex9"]


def test_licao_sem_exercicios_e_entrada_nao_dict(client, env):
    set_lessons(env, ["lixo", {"id": "l1", "title": "Lição 1"}])
    set_exercises(env, [])
    assert client.get("/courses/c1/lessons/l1").status_code == 200
    assert last_ctx(env)["exercises"] == []
    assert last_ctx(env)["next_lesson"] is None


def test_licao_sem_id_nao_busca_exercicios(client, env):
    set_lessons(env, [{"title": "Sem id"}])
    assert client.get("/courses/c1/lessons/None").status_code == 200
    assert last_ctx(env)["exercises"] == []
    assert last_ctx(env)["title"] == "Sem id"


def test_licao_erro_ao_marcar_progresso_nao_quebra(client, env):
    env.progress.mark_lesson_complete.side_effect = RuntimeError("disco cheio")
    assert client.get("/courses/c1/lessons/l1").status_code == 200


# ---------------------------------------------------------------- editor de exercício


def test_editor_curso_nao_encontrado(client, env):
    assert client.get("/courses/nope/exercise/ex1/editor").status_code == 404


def test_editor_sem_exercises_file_500(client, env):
    set_course(env, {"id": "c1", "lessons_file": "basic/lessons.json"})
    assert client.get("/courses/c1/exercise/ex1/editor").status_code == 500
    assert env.rendered[-1][0] == "500.html"


def test_editor_exercicio_nao_encontrado_com_entrada_nao_dict(client, env):
    set_exercises(env, ["lixo", {"id": "outro", "lesson_id": "l1", "level": "básico"}])
    assert client.get("/courses/c1/exercise/ex1/editor").status_code == 404


def test_editor_nivel_incompativel_404(client, env):
    set_exercises(env, [{"id": "ex1", "lesson_id": "l1", "level": "avançado", "title": "x"}])
    assert client.get("/courses/c1/exercise/ex1/editor").status_code == 404


def test_editor_nivel_incompativel_depois_compativel(client, env):
    set_exercises(
        env,
        [
            {"id": "ex1", "lesson_id": "l1", "level": "avançado", "title": "errado"},
            {"id": "ex1", "lesson_id": "l1", "level": "básico", "title": "certo"},
        ],
    )
    assert client.get("/courses/c1/exercise/ex1/editor").status_code == 200
    assert last_ctx(env)["exercise"]["title"] == "certo"


def test_editor_proximo_exercicio_mesma_licao(client, env):
    assert client.get("/courses/c1/exercise/ex1/editor").status_code == 200
    ctx = last_ctx(env)
    assert env.rendered[-1][0] == "exercise_editor.html"
    assert ctx["lesson"]["id"] == "l1"
    assert ctx["next_exercise"]["id"] == "ex2"
    assert ctx["next_lesson"] is None
    assert ctx["title"] == "Editor: Ex 1"


def test_editor_sem_proximo_exercicio_vai_para_proxima_licao(client, env):
    assert client.get("/courses/c1/exercise/ex2/editor").status_code == 200
    ctx = last_ctx(env)
    assert ctx["next_exercise"] is None
    assert ctx["next_lesson"]["id"] == "l2"


def test_editor_ultimo_exercicio_ultima_licao(client, env):
    assert client.get("/courses/c1/exercise/ex3/editor").status_code == 200
    ctx = last_ctx(env)
    assert ctx["lesson"]["id"] == "l2"
    assert ctx["next_exercise"] is None
    assert ctx["next_lesson"] is None


def test_editor_exercicio_sem_lesson_id(client, env):
    set_exercises(env, [{"id": "ex9", "level": "básico", "title": "solto"}])
    assert client.get("/courses/c1/exercise/ex9/editor").status_code == 200
    assert last_ctx(env)["lesson"] is None
    assert last_ctx(env)["next_lesson"] is None


def test_editor_sem_lessons_file_no_curso(client, env):
    course = copy.deepcopy(COURSE)
    del course["lessons_file"]
    set_course(env, course)
    assert client.get("/courses/c1/exercise/ex2/editor").status_code == 200
    assert last_ctx(env)["lesson"] is None
    assert last_ctx(env)["next_lesson"] is None


def test_editor_licao_do_exercicio_inexistente(client, env):
    set_exercises(env, [{"id": "ex9", "lesson_id": "fantasma", "level": "básico", "title": "x"}])
    assert client.get("/courses/c1/exercise/ex9/editor").status_code == 200
    assert last_ctx(env)["lesson"] is None


def test_editor_curso_sem_level(client, env):
    course = copy.deepcopy(COURSE)
    del course["level"]
    set_course(env, course)
    set_exercises(env, [{"id": "ex9", "lesson_id": "l1", "level": "avançado", "title": "x"}])
    assert client.get("/courses/c1/exercise/ex9/editor").status_code == 200


# ---------------------------------------------------------------- API cursos/lições/exercícios


def test_api_cursos_sucesso(client, env):
    resp = client.get("/api/courses")
    assert resp.status_code == 200
    assert resp.get_json()[0]["id"] == "c1"


def test_api_cursos_erro_interno(client, env):
    env.course.get_courses.side_effect = RuntimeError("boom")
    resp = client.get("/api/courses")
    assert resp.status_code == 500
    assert resp.get_json() == {"error": "Erro interno do servidor"}


def test_api_licoes_sucesso(client, env):
    resp = client.get("/api/courses/c1/lessons")
    assert resp.status_code == 200
    assert [lesson["id"] for lesson in resp.get_json()] == ["l1", "l2"]


def test_api_licoes_curso_nao_encontrado(client, env):
    resp = client.get("/api/courses/nope/lessons")
    assert resp.status_code == 404
    assert resp.get_json() == {"error": "Curso não encontrado"}


def test_api_licoes_sem_arquivo_500(client, env):
    set_course(env, {"id": "c1"})
    resp = client.get("/api/courses/c1/lessons")
    assert resp.status_code == 500
    assert "não definido" in resp.get_json()["error"]


def test_api_exercicios_sucesso(client, env):
    resp = client.get("/api/courses/c1/exercises")
    assert resp.status_code == 200
    assert len(resp.get_json()) == 3


def test_api_exercicios_curso_nao_encontrado(client, env):
    assert client.get("/api/courses/nope/exercises").status_code == 404


def test_api_exercicios_sem_arquivo_500(client, env):
    set_course(env, {"id": "c1"})
    resp = client.get("/api/courses/c1/exercises")
    assert resp.status_code == 500
    assert "não definido" in resp.get_json()["error"]


# ---------------------------------------------------------------- API execute-code


@pytest.mark.parametrize("payload", [{}, {"outro": 1}])
def test_execute_payload_invalido(client, env, payload):
    resp = client.post("/api/execute-code", json=payload)
    assert resp.status_code == 400
    assert resp.get_json()["success"] is False


def test_execute_sucesso(client, env):
    env.executor.return_value = exec_result(0, stdout="oi\n")
    resp = client.post("/api/execute-code", json={"code": "print('oi')"})
    assert resp.get_json() == {"success": True, "output": "oi\n", "details": ""}


def test_execute_falha_com_stderr(client, env):
    env.executor.return_value = exec_result(1, stdout="parcial", stderr="NameError: x")
    data = client.post("/api/execute-code", json={"code": "x"}).get_json()
    assert data == {"success": False, "output": "parcial", "details": "NameError: x"}


def test_execute_falha_syntax_sem_stderr(client, env):
    env.executor.return_value = exec_result(1, error_type="SyntaxError")
    data = client.post("/api/execute-code", json={"code": "def :"}).get_json()
    assert data["details"] == "Erro de sintaxe no código."


def test_execute_falha_generica_sem_stderr(client, env):
    env.executor.return_value = exec_result(1, error_type="ValueError")
    data = client.post("/api/execute-code", json={"code": "raise ValueError"}).get_json()
    assert data["details"] == "Erro durante a execução do código."


def test_execute_executor_explode_500(client, env):
    env.executor.side_effect = RuntimeError("executor caiu")
    resp = client.post("/api/execute-code", json={"code": "print(1)"})
    assert resp.status_code == 500
    assert "executor caiu" in resp.get_json()["details"]


# ---------------------------------------------------------------- API check-exercise


def _check(client, **over):
    payload = {"course_id": "c1", "exercise_id": "ex1", "code": "print('oi')"}
    payload.update(over)
    return client.post("/api/check-exercise", json=payload)


@pytest.mark.parametrize(
    "payload",
    [{}, {"course_id": "c1"}, {"course_id": "c1", "exercise_id": "ex1"}],
)
def test_check_payload_invalido(client, env, payload):
    resp = client.post("/api/check-exercise", json=payload)
    assert resp.status_code == 400
    assert resp.get_json()["success"] is False


def test_check_curso_nao_encontrado(client, env):
    resp = _check(client, course_id="nope")
    assert resp.status_code == 404
    assert "Curso 'nope' não encontrado" in resp.get_json()["details"]


def test_check_sem_exercises_file_500(client, env):
    set_course(env, {"id": "c1"})
    resp = _check(client)
    assert resp.status_code == 500
    assert "não definido" in resp.get_json()["details"]


def test_check_exercicio_nao_encontrado_e_nivel_incompativel(client, env):
    set_exercises(
        env,
        [
            "lixo",
            {"id": "ex1", "lesson_id": "l1", "level": "avançado", "test_code": ""},
        ],
    )
    resp = _check(client)
    assert resp.status_code == 404
    assert "Exercício 'ex1' não encontrado" in resp.get_json()["details"]


def test_check_teste_passa_com_stats_e_conquista(client, env):
    env.executor.side_effect = [
        exec_result(0, stdout="oi\n"),
        exec_result(0, stdout="SUCCESS\n"),
    ]
    env.achievement.check_new_achievements.return_value = [{"id": "a1", "name": "Conquista 1"}]
    resp = _check(client, user_id="u9")
    data = resp.get_json()
    assert resp.status_code == 200
    assert data["success"] is True
    assert data["output"] == "oi\nSUCCESS\n"
    assert data["details"] == "Teste passou."
    assert data["stats"] == {
        "attempts": 1,
        "successful_attempts": 1,
        "failed_attempts": 0,
        "first_try": True,
    }
    assert data["new_achievements"][0]["id"] == "a1"
    # test_code recebe a saída do usuário via execution_globals
    _, kwargs = env.executor.call_args_list[1]
    assert kwargs["execution_globals"] == {"output": "oi\n"}
    env.progress.mark_exercise_attempt.assert_called_once_with("u9", "c1", "ex1", success=True)


def test_check_teste_falha_com_error_type(client, env):
    env.executor.side_effect = [
        exec_result(0, stdout="errado\n"),
        exec_result(1, stderr="assert falhou", error_type="AssertionError"),
    ]
    env.progress.mark_exercise_attempt.return_value = {
        "exercises": {"ex1": {"attempts": 3, "successful_attempts": 1, "failed_attempts": 2}}
    }
    data = _check(client).get_json()
    assert data["success"] is False
    assert data["details"] == "AssertionError: assert falhou"
    assert data["stats"]["attempts"] == 3
    assert data["stats"]["first_try"] is False


def test_check_teste_falha_so_stderr(client, env):
    env.executor.side_effect = [exec_result(0), exec_result(1, stderr="detalhe do teste")]
    data = _check(client).get_json()
    assert data["success"] is False
    assert data["details"] == "detalhe do teste"


def test_check_teste_falha_sem_stderr(client, env):
    env.executor.side_effect = [exec_result(0), exec_result(1)]
    data = _check(client).get_json()
    assert data["success"] is False
    assert data["details"] == "Teste falhou sem stderr específico."


def test_check_teste_passa_com_stderr(client, env):
    env.executor.side_effect = [exec_result(0, stdout="oi\n"), exec_result(0, stderr="aviso")]
    data = _check(client).get_json()
    assert data["success"] is True
    assert data["details"] == "aviso"


def test_check_codigo_usuario_falha_com_stderr(client, env):
    env.executor.return_value = exec_result(1, stderr="SyntaxError: inválido", error_type="SyntaxError")
    data = _check(client).get_json()
    assert data["success"] is False
    assert data["details"] == "SyntaxError: inválido"
    assert env.executor.call_count == 1  # não roda o test_code


def test_check_codigo_usuario_falha_sem_stderr(client, env):
    env.executor.return_value = exec_result(1)
    data = _check(client).get_json()
    assert data["success"] is False
    assert data["details"] == "Erro de sintaxe ou execução no seu código."


def test_check_sem_test_code_sucesso(client, env):
    env.executor.return_value = exec_result(0, stdout="livre\n")
    data = _check(client, exercise_id="ex2").get_json()
    assert data["success"] is True
    assert data["output"] == "livre\n"
    assert "nenhum teste automático" in data["details"]


def test_check_sem_test_code_falha(client, env):
    env.executor.return_value = exec_result(1, stderr="boom")
    data = _check(client, exercise_id="ex2").get_json()
    assert data["success"] is False
    assert data["details"] == "Erro ao executar o código: boom"


def test_check_progresso_explode_stats_fallback_sucesso(client, env):
    env.executor.side_effect = [exec_result(0), exec_result(0)]
    env.progress.mark_exercise_attempt.side_effect = RuntimeError("sem disco")
    data = _check(client).get_json()
    assert data["success"] is True
    assert data["stats"] == {
        "attempts": 1,
        "successful_attempts": 1,
        "failed_attempts": 0,
        "first_try": True,
    }


def test_check_progresso_explode_stats_fallback_falha(client, env):
    env.executor.return_value = exec_result(1, stderr="boom")
    env.progress.mark_exercise_attempt.side_effect = RuntimeError("sem disco")
    data = _check(client).get_json()
    assert data["success"] is False
    assert data["stats"]["successful_attempts"] == 0
    assert data["stats"]["failed_attempts"] == 1


def test_check_executor_explode_500(client, env):
    env.executor.side_effect = RuntimeError("executor caiu")
    resp = _check(client)
    assert resp.status_code == 500
    assert "Erro interno do servidor ao verificar" in resp.get_json()["details"]


def test_check_curso_sem_level(client, env):
    course = copy.deepcopy(COURSE)
    del course["level"]
    set_course(env, course)
    set_exercises(env, [{"id": "ex1", "lesson_id": "l1", "level": "avançado", "test_code": ""}])
    env.executor.return_value = exec_result(0, stdout="ok\n")
    assert _check(client).get_json()["success"] is True


# ---------------------------------------------------------------- API progresso


@pytest.mark.parametrize("payload", [{}, {"course_id": "c1"}])
def test_progresso_licao_payload_invalido(client, env, payload):
    resp = client.post("/api/progress/lesson", json=payload)
    assert resp.status_code == 400
    assert resp.get_json()["success"] is False


def test_progresso_licao_sucesso(client, env):
    env.achievement.check_new_achievements.return_value = [{"id": "a1"}]
    resp = client.post(
        "/api/progress/lesson",
        json={"course_id": "c1", "lesson_id": "l1", "user_id": "u2"},
    )
    data = resp.get_json()
    assert resp.status_code == 200
    assert data["success"] is True
    assert data["message"] == "Lição marcada como completa"
    assert data["new_achievements"] == [{"id": "a1"}]
    env.progress.mark_lesson_complete.assert_called_once_with("u2", "c1", "l1")


def test_progresso_licao_erro_500(client, env):
    env.progress.mark_lesson_complete.side_effect = RuntimeError("falhou")
    resp = client.post("/api/progress/lesson", json={"course_id": "c1", "lesson_id": "l1"})
    assert resp.status_code == 500
    assert "falhou" in resp.get_json()["message"]


@pytest.mark.parametrize("payload", [{}, {"exercise_id": "ex1"}])
def test_progresso_exercicio_payload_invalido(client, env, payload):
    assert client.post("/api/progress/exercise", json=payload).status_code == 400


def test_progresso_exercicio_sucesso_defaults(client, env):
    resp = client.post("/api/progress/exercise", json={"course_id": "c1", "exercise_id": "ex1"})
    assert resp.status_code == 200
    assert resp.get_json()["message"] == "Exercício atualizado"
    env.progress.mark_exercise_complete.assert_called_once_with("default", "c1", "ex1", True, 1)


def test_progresso_exercicio_sucesso_explicito(client, env):
    client.post(
        "/api/progress/exercise",
        json={"course_id": "c1", "exercise_id": "ex1", "success": False, "attempts": 4, "user_id": "u3"},
    )
    env.progress.mark_exercise_complete.assert_called_once_with("u3", "c1", "ex1", False, 4)


def test_progresso_exercicio_erro_500(client, env):
    env.progress.mark_exercise_complete.side_effect = RuntimeError("falhou")
    resp = client.post("/api/progress/exercise", json={"course_id": "c1", "exercise_id": "ex1"})
    assert resp.status_code == 500


def test_progresso_curso_sucesso_com_arquivos(client, env):
    resp = client.get("/api/progress/course/c1?user_id=u5")
    data = resp.get_json()
    assert resp.status_code == 200
    assert data["success"] is True
    assert data["course"]["id"] == "c1"
    assert data["statistics"] == {"percentage": 50}
    assert len(data["lessons"]) == 2
    assert len(data["exercises"]) == 3
    env.progress.get_course_statistics.assert_called_once_with("u5", "c1", 2, 3)


def test_progresso_curso_sem_arquivos(client, env):
    set_course(env, {"id": "c1"})
    data = client.get("/api/progress/course/c1").get_json()
    assert data["lessons"] == []
    assert data["exercises"] == []
    env.progress.get_course_statistics.assert_called_once_with("default", "c1", 0, 0)


def test_progresso_curso_nao_encontrado(client, env):
    resp = client.get("/api/progress/course/nope")
    assert resp.status_code == 404
    assert resp.get_json()["message"] == "Curso não encontrado"


def test_progresso_curso_erro_500(client, env):
    env.progress.get_course_statistics.side_effect = RuntimeError("stats caiu")
    resp = client.get("/api/progress/course/c1")
    assert resp.status_code == 500
    assert "stats caiu" in resp.get_json()["message"]


def test_progresso_usuario_sucesso(client, env):
    data = client.get("/api/progress/user?user_id=u7").get_json()
    assert data == {"success": True, "statistics": {"total_lessons": 3}}
    env.progress.get_all_statistics.assert_called_once_with("u7")


def test_progresso_usuario_erro_500(client, env):
    env.progress.get_all_statistics.side_effect = RuntimeError("caiu")
    resp = client.get("/api/progress/user")
    assert resp.status_code == 500
    assert resp.get_json()["success"] is False


# ---------------------------------------------------------------- API conquistas


def test_conquistas_mistas(client, env):
    data = client.get("/api/achievements?user_id=u1").get_json()
    assert data["success"] is True
    ach = data["achievements"]
    assert [a["id"] for a in ach["unlocked"]] == ["a1"]
    assert ach["unlocked"][0]["unlocked_at"] == "2026-01-01T00:00:00"
    assert [a["id"] for a in ach["locked"]] == ["a2"]
    assert ach["stats"] == {"total": 2, "unlocked": 1, "percentage": 50.0}


def test_conquistas_nenhuma_definida(client, env):
    env.achievement.get_all_achievements.return_value = []
    env.progress.get_unlocked_achievements.return_value = []
    data = client.get("/api/achievements").get_json()
    assert data["achievements"]["stats"] == {"total": 0, "unlocked": 0, "percentage": 0.0}


def test_conquistas_todas_desbloqueadas(client, env):
    env.progress.get_unlocked_achievements.return_value = [
        {"id": "a2", "unlocked_at": "t2"},
        {"id": "a1", "unlocked_at": "t1"},
    ]
    data = client.get("/api/achievements").get_json()
    assert data["achievements"]["stats"]["percentage"] == 100.0
    assert data["achievements"]["locked"] == []


def test_conquistas_erro_500(client, env):
    env.achievement.get_all_achievements.side_effect = RuntimeError("caiu")
    resp = client.get("/api/achievements")
    assert resp.status_code == 500
    assert "caiu" in resp.get_json()["message"]


def test_conquistas_desbloqueadas_sucesso(client, env):
    data = client.get("/api/achievements/unlocked").get_json()
    assert data["success"] is True
    assert [a["id"] for a in data["unlocked"]] == ["a1"]
    assert data["unlocked"][0]["unlocked_at"] == "2026-01-01T00:00:00"


def test_conquistas_desbloqueadas_nenhuma(client, env):
    env.progress.get_unlocked_achievements.return_value = []
    assert client.get("/api/achievements/unlocked").get_json()["unlocked"] == []


def test_conquistas_desbloqueadas_erro_500(client, env):
    env.progress.get_unlocked_achievements.side_effect = RuntimeError("caiu")
    assert client.get("/api/achievements/unlocked").status_code == 500


def test_check_conquistas_nenhuma_nova_sem_json(client, env):
    resp = client.post("/api/achievements/check")
    data = resp.get_json()
    assert resp.status_code == 200
    assert data["newly_unlocked"] == []
    assert data["message"] == "Nenhuma nova conquista desbloqueada"
    env.achievement.check_new_achievements.assert_called_once_with("default", env.progress)


def test_check_conquistas_uma_nova(client, env):
    env.achievement.check_new_achievements.return_value = [{"id": "a9"}]  # sem name: usa id no log
    data = client.post("/api/achievements/check", json={"user_id": "u8"}).get_json()
    assert data["message"] == "1 nova conquista desbloqueada"
    env.achievement.check_new_achievements.assert_called_once_with("u8", env.progress)


def test_check_conquistas_varias_novas(client, env):
    env.achievement.check_new_achievements.return_value = [
        {"id": "a1", "name": "Um"},
        {"id": "a2", "name": "Dois"},
    ]
    data = client.post("/api/achievements/check", json={}).get_json()
    assert data["message"] == "2 novas conquistas desbloqueadas"


def test_check_conquistas_payload_null_400(client, env):
    resp = client.post("/api/achievements/check", data="null", content_type="application/json")
    assert resp.status_code == 400
    assert resp.get_json() == {"success": False, "message": "Payload inválido"}


def test_check_conquistas_erro_500(client, env):
    env.achievement.check_new_achievements.side_effect = RuntimeError("caiu")
    resp = client.post("/api/achievements/check", json={})
    assert resp.status_code == 500
    assert "caiu" in resp.get_json()["message"]


# ---------------------------------------------------------------- rota legada


def _legacy(client, course="c1", exercise="ex1", **kwargs):
    return client.post(f"/submit_exercise/{course}/{exercise}", **kwargs)


def test_legada_sem_code_400(client, env):
    resp = _legacy(client, json={})
    assert resp.status_code == 400
    assert resp.get_json()["details"] == "O campo 'code' é obrigatório."


def test_legada_form_data_via_http_retorna_415(client, env):
    # Bug documentado: request.get_json() estoura 415 antes do fallback de
    # form-data, então o branch de formulário é inalcançável via HTTP.
    resp = _legacy(client, data={"code": "print(1)"})
    assert resp.status_code == 415


def test_legada_form_data_branch_com_request_mockado(client, env, monkeypatch):
    fake_request = SimpleNamespace(get_json=lambda: None, form={"code": "print('form')"})
    monkeypatch.setattr(app_module, "request", fake_request)
    env.executor.return_value = exec_result(0, stdout="form\n")
    with app_module.app.test_request_context():
        resp = app_module.submit_exercise_solution_legacy("c1", "ex1")
    assert resp.get_json()["success"] is True
    assert resp.get_json()["output"] == "form\n"


def test_legada_curso_nao_encontrado(client, env):
    resp = _legacy(client, course="nope", json={"code": "print(1)"})
    assert resp.status_code == 404


def test_legada_sem_exercises_file_500(client, env):
    set_course(env, {"id": "c1"})
    assert _legacy(client, json={"code": "print(1)"}).status_code == 500


def test_legada_exercicio_nao_encontrado_e_nivel(client, env):
    set_exercises(
        env,
        ["lixo", {"id": "ex1", "lesson_id": "l1", "level": "avançado", "test_code": ""}],
    )
    resp = _legacy(client, json={"code": "print(1)"})
    assert resp.status_code == 404
    assert "Exercício 'ex1' não encontrado" in resp.get_json()["details"]


def test_legada_sucesso_com_test_code(client, env):
    env.executor.return_value = exec_result(0, stdout="oi\nSUCCESS\n")
    data = _legacy(client, json={"code": "print('oi')  "}).get_json()
    assert data["success"] is True
    # código do usuário (rstrip) concatenado com o test_code
    (full_code,), _ = env.executor.call_args
    assert full_code == "print('oi')\n\nassert True"


def test_legada_falha_com_stderr(client, env):
    env.executor.return_value = exec_result(1, stderr="NameError: x")
    data = _legacy(client, json={"code": "x"}).get_json()
    assert data["success"] is False
    assert data["details"] == "NameError: x"


@pytest.mark.parametrize(
    "error_type,esperado",
    [
        ("SyntaxError", "Erro de sintaxe no código ou nos testes."),
        ("AssertionError", "Falha na asserção do teste."),
        ("ValueError", "Erro durante a execução do código de verificação."),
    ],
)
def test_legada_falha_sem_stderr_por_tipo(client, env, error_type, esperado):
    env.executor.return_value = exec_result(1, error_type=error_type)
    assert _legacy(client, json={"code": "x"}).get_json()["details"] == esperado


def test_legada_sem_test_code_sucesso(client, env):
    env.executor.return_value = exec_result(0, stdout="livre\n")
    data = _legacy(client, exercise="ex2", json={"code": "print('livre')"}).get_json()
    assert data["success"] is True
    assert data["details"] == "Código executado com sucesso (nenhum teste automático)."


def test_legada_sem_test_code_falha(client, env):
    env.executor.return_value = exec_result(1, stderr="boom")
    data = _legacy(client, exercise="ex2", json={"code": "x"}).get_json()
    assert data["success"] is False
    assert data["details"] == "Erro ao executar o código: boom"


def test_legada_executor_explode_500(client, env):
    env.executor.side_effect = RuntimeError("caiu")
    resp = _legacy(client, json={"code": "print(1)"})
    assert resp.status_code == 500
    assert "Erro interno: caiu" in resp.get_json()["details"]


def test_legada_curso_sem_level(client, env):
    course = copy.deepcopy(COURSE)
    del course["level"]
    set_course(env, course)
    set_exercises(env, [{"id": "ex1", "lesson_id": "l1", "level": "avançado", "test_code": ""}])
    env.executor.return_value = exec_result(0, stdout="ok\n")
    assert _legacy(client, json={"code": "print(1)"}).get_json()["success"] is True


# ---------------------------------------------------------------- errorhandlers


def test_404_html(client, env):
    resp = client.get("/rota-que-nao-existe")
    assert resp.status_code == 404
    assert env.rendered[-1][0] == "404.html"


def test_404_json(client, env):
    resp = client.get("/rota-que-nao-existe", headers={"Accept": "application/json"})
    assert resp.status_code == 404
    assert "error" in resp.get_json()


def test_500_json_via_abort(client, env):
    set_course(env, {"id": "c1"})  # sem lessons_file -> abort(500)
    resp = client.get("/courses/c1/lessons/l1", headers={"Accept": "application/json"})
    assert resp.status_code == 500
    assert "Configuração de lições ausente" in resp.get_json()["error"]


def test_errorhandler_404_direto_html_e_json(env):
    with app_module.app.test_request_context("/x", headers={"Accept": "text/html"}):
        body, status = app_module.page_not_found(NotFound(description="sumiu"))
    assert status == 404
    assert body == "TEMPLATE:404.html"
    assert last_ctx(env)["error_message"] == "sumiu"

    with app_module.app.test_request_context("/x", headers={"Accept": "application/json"}):
        resp, status = app_module.page_not_found(NotFound(description="sumiu"))
    assert status == 404
    assert resp.get_json() == {"error": "sumiu"}


def test_errorhandler_500_direto_html_e_json(env):
    with app_module.app.test_request_context("/x", headers={"Accept": "text/html"}):
        body, status = app_module.internal_server_error(InternalServerError(description="quebrou"))
    assert status == 500
    assert body == "TEMPLATE:500.html"
    assert last_ctx(env)["error_message"] == "quebrou"

    with app_module.app.test_request_context("/x", headers={"Accept": "application/json"}):
        resp, status = app_module.internal_server_error(InternalServerError(description="quebrou"))
    assert status == 500
    assert resp.get_json() == {"error": "quebrou"}


# ---------------------------------------------------------------- templates reais (dados do conftest)


def test_templates_reais_paginas(client, app_test_data):
    for path in [
        "/",
        "/courses",
        "/courses/python-basico",
        "/courses/python-basico/roadmap",
        "/courses/python-basico/lessons/introducao-python",
        "/courses/python-basico/exercise/ex-introducao-1/editor",
        "/editor",
        "/achievements",
    ]:
        resp = client.get(path)
        assert resp.status_code == 200, path


def test_template_real_404_html_e_json(client, app_test_data):
    resp = client.get("/nao-existe")
    assert resp.status_code == 404
    resp = client.get("/nao-existe", headers={"Accept": "application/json"})
    assert resp.status_code == 404
    assert "error" in resp.get_json()


def test_api_real_com_dados_do_conftest(client, app_test_data):
    cursos = client.get("/api/courses").get_json()
    assert any(c["id"] == "python-basico" for c in cursos)
    licoes = client.get("/api/courses/python-basico/lessons").get_json()
    assert licoes[0]["id"] == "introducao-python"
    exercicios = client.get("/api/courses/python-basico/exercises").get_json()
    assert any(e["id"] == "ex-introducao-5" for e in exercicios)


def test_execute_e_check_reais(client, app_test_data):
    data = client.post("/api/execute-code", json={"code": "print('real')"}).get_json()
    assert data["success"] is True
    assert "real" in data["output"]

    data = client.post(
        "/api/check-exercise",
        json={
            "course_id": "python-basico",
            "exercise_id": "ex-introducao-5",
            "code": "print('Olá, Python!')",
        },
    ).get_json()
    assert data["success"] is True
    assert "SUCCESS" in data["output"]
