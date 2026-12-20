"""
Testes de cobertura dos módulos restantes (meta >= 90% em cada):
progress_manager, content_renderer, achievement_manager, data_migration,
code_executor, condition_evaluator e condition_validator.
"""

import json
import sys
from datetime import datetime

import pytest

from projects import content_renderer, data_migration
from projects.achievement_manager import AchievementManager
from projects.code_executor import execute_code, execute_test
from projects.condition_evaluator import (
    AllCoursesCompleteEvaluator,
    ConditionEvaluator,
    ConditionEvaluatorStrategy,
    CourseCompleteEvaluator,
    ExerciseAfterAttemptsEvaluator,
    ExerciseCountEvaluator,
    LessonCountEvaluator,
    LessonsInDayEvaluator,
    PerfectExercisesEvaluator,
)
from projects.condition_validator import AchievementValidator, ConditionValidator
from projects.content_renderer import (
    ContentRenderer,
    ContentRendererFactory,
    MarkdownRenderer,
    PlainTextRenderer,
    _is_safe_url,
    render_content,
    sanitize_html,
)
from projects.data_migration import main as migration_main
from projects.data_migration import migrate_file, migrate_user_progress
from projects.progress_manager import ProgressManager

# ---------------------------------------------------------------------------
# progress_manager
# ---------------------------------------------------------------------------


@pytest.fixture
def pm(tmp_path):
    return ProgressManager(str(tmp_path))


class TestProgressManagerInitLoadSave:
    def test_init_cria_arquivo_e_recarrrega(self, tmp_path):
        manager = ProgressManager(str(tmp_path))
        assert manager.progress_file.exists()
        manager.get_user_progress("u1")
        outro = ProgressManager(str(tmp_path))
        assert "u1" in outro.progress_data["users"]

    def test_init_diretorio_inexistente_nao_explode(self, tmp_path):
        manager = ProgressManager(str(tmp_path / "nao-existe"))
        assert manager.progress_data == {"users": {}}

    def test_load_arquivo_inexistente(self, pm):
        pm.progress_file.unlink()
        assert pm._load_progress() == {"users": {}}

    @pytest.mark.parametrize(
        "conteudo,esperado_users",
        [
            ("[1, 2]", {}),  # não é dict
            ('{"outro": 1}', {}),  # sem 'users'
            ('{"users": "x"}', {}),  # 'users' não é dict
            ('{"users": {"a": {}}}', {"a": {}}),
            ("{json invalido", {}),
        ],
    )
    def test_load_formatos(self, pm, conteudo, esperado_users):
        pm.progress_file.write_text(conteudo, encoding="utf-8")
        assert pm._load_progress()["users"] == esperado_users

    def test_load_erro_io(self, pm, tmp_path):
        pm.progress_file = tmp_path  # diretório: open levanta IsADirectoryError
        assert pm._load_progress() == {"users": {}}

    def test_save_erro_io(self, pm, tmp_path):
        pm.progress_file = tmp_path
        pm._save_progress()  # não deve levantar

    def test_save_persiste(self, pm):
        pm.progress_data["users"]["x"] = {"courses": {}}
        pm._save_progress()
        salvo = json.loads(pm.progress_file.read_text(encoding="utf-8"))
        assert "x" in salvo["users"]
        assert "last_updated" in salvo


class TestProgressManagerUser:
    def test_usuario_novo_e_existente(self, pm):
        user = pm.get_user_progress("u1")
        assert user["total_lessons_completed"] == 0
        assert pm.get_user_progress("u1") is user
        assert pm.get_user_progress()["courses"] == {}  # default

    @pytest.mark.parametrize(
        "progress_data",
        ["nao-dict", {}, {"users": "x"}],
    )
    def test_progress_data_corrompido(self, pm, progress_data):
        pm.progress_data = progress_data
        assert pm.get_user_progress("u")["courses"] == {}

    def test_usuario_corrompido_reinicializa(self, pm):
        pm.progress_data["users"]["u"] = "corrompido"
        user = pm.get_user_progress("u")
        assert user["achievements"] == []
        assert user["achievement_stats"]["lessons_in_day"] == 0

    def test_campos_invalidos_e_conquistas_invalidas_filtradas(self, pm):
        pm.progress_data["users"]["u"] = {
            "courses": {},
            "achievements": [{"id": "ok"}, {"sem_id": 1}, "lixo"],
            "achievement_stats": "invalido",
        }
        user = pm.get_user_progress("u")
        assert user["achievements"] == [{"id": "ok"}]
        assert user["achievement_stats"]["perfect_exercises_count"] == 0

    def test_achievements_ausente(self, pm):
        pm.progress_data["users"]["u"] = {"courses": {}}
        user = pm.get_user_progress("u")
        assert user["achievements"] == []
        assert "achievement_stats" in user


class TestProgressManagerCourseLessonExercise:
    def test_curso_novo_e_existente(self, pm):
        curso = pm.get_course_progress("u", "c1")
        assert curso["completed"] is False
        assert pm.get_course_progress("u", "c1") is curso

    def test_licao_nova_mesmo_dia_e_repetida(self, pm):
        pm.mark_lesson_complete("u", "c1", "l1")
        stats = pm.get_achievement_stats("u")
        assert stats["lessons_in_day"] == 1
        assert stats["last_activity_date"] == datetime.now().date().isoformat()

        pm.mark_lesson_complete("u", "c1", "l2")  # mesmo dia: incrementa
        assert pm.get_achievement_stats("u")["lessons_in_day"] == 2
        assert pm.get_user_progress("u")["total_lessons_completed"] == 2

        curso = pm.mark_lesson_complete("u", "c1", "l1")  # repetida: não conta de novo
        assert curso["lessons"]["l1"]["completed"] is True
        assert pm.get_user_progress("u")["total_lessons_completed"] == 2

    def test_exercicio_falha_depois_sucesso(self, pm):
        curso = pm.mark_exercise_attempt("u", "c1", "e1", success=False)
        assert curso["exercises"]["e1"]["failed_attempts"] == 1
        assert curso["exercises"]["e1"]["completed"] is False

        curso = pm.mark_exercise_attempt("u", "c1", "e1", success=True)
        ex = curso["exercises"]["e1"]
        assert ex["completed"] is True
        assert ex["first_attempt_success"] is False
        assert pm.get_perfect_exercises_count("u") == 0

        # sucesso de novo já completo: não conta de novo
        pm.mark_exercise_attempt("u", "c1", "e1", success=True)
        assert pm.get_user_progress("u")["total_exercises_completed"] == 1

    def test_exercicio_perfeito_primeira_tentativa(self, pm):
        curso = pm.mark_exercise_attempt("u", "c1", "e1", success=True)
        assert curso["exercises"]["e1"]["first_attempt_success"] is True
        assert pm.get_perfect_exercises_count("u") == 1

    def test_mark_exercise_complete_legado(self, pm):
        curso = pm.mark_exercise_complete("u", "c1", "e1")
        assert curso["exercises"]["e1"]["completed"] is True

    def test_mark_exercise_complete_old(self, pm):
        curso = pm._mark_exercise_complete_old("u", "c1", "e1", success=True, attempts=1)
        assert curso["exercises"]["e1"]["first_attempt_success"] is True

        curso = pm._mark_exercise_complete_old("u", "c1", "e2", success=False, attempts=2)
        assert curso["exercises"]["e2"]["completed"] is False
        assert curso["exercises"]["e2"]["completed_at"] is None

        # existente incompleto -> completa
        curso = pm._mark_exercise_complete_old("u", "c1", "e2", success=True, attempts=1)
        assert curso["exercises"]["e2"]["completed"] is True
        assert curso["exercises"]["e2"]["attempts"] == 3

        # existente já completo -> só soma tentativas
        curso = pm._mark_exercise_complete_old("u", "c1", "e2", success=True, attempts=1)
        assert curso["exercises"]["e2"]["attempts"] == 4
        assert pm.get_user_progress("u")["total_exercises_completed"] == 2


class TestProgressManagerStatsAchievements:
    def test_estatisticas_curso(self, pm):
        pm.mark_lesson_complete("u", "c1", "l1")
        pm.mark_exercise_attempt("u", "c1", "e1", success=True)
        stats = pm.get_course_statistics("u", "c1", total_lessons=2, total_exercises=1)
        assert stats["lessons_percentage"] == 50.0
        assert stats["exercises_percentage"] == 100.0
        assert stats["overall_percentage"] == 75.0
        assert stats["is_complete"] is False

        stats_zero = pm.get_course_statistics("u", "c1", total_lessons=0, total_exercises=0)
        assert stats_zero["lessons_percentage"] == 0
        assert stats_zero["exercises_percentage"] == 0

    def test_estatisticas_gerais_e_curso_completo(self, pm):
        pm.mark_lesson_complete("u", "c1", "l1")
        pm.get_course_progress("u", "c1")["completed"] = True
        geral = pm.get_all_statistics("u")
        assert geral["total_courses_started"] == 1
        assert geral["total_courses_completed"] == 1
        assert geral["total_lessons_completed"] == 1
        assert pm.get_all_statistics()["user_id"] == "default"
        assert pm.is_course_complete("u", "c1", total_lessons=1) is True
        assert pm.is_course_complete("u", "c1", total_lessons=2) is False

    def test_unlock_e_listagem(self, pm):
        assert pm.unlock_achievement("u", "a1") is True
        assert pm.unlock_achievement("u", "a1") is False
        desbloqueadas = pm.get_unlocked_achievements("u")
        assert [a["id"] for a in desbloqueadas] == ["a1"]
        assert pm.get_all_statistics("u")["achievements_count"] == 1

    def test_licoes_hoje(self, pm):
        assert pm.get_lessons_completed_today("u") == 0  # sem atividade
        pm.mark_lesson_complete("u", "c1", "l1")
        assert pm.get_lessons_completed_today("u") == 1
        pm.get_user_progress("u")["achievement_stats"]["last_activity_date"] = "2000-01-01"
        assert pm.get_lessons_completed_today("u") == 0

    def test_has_exercise_after_attempts(self, pm):
        assert pm.has_exercise_after_attempts("u", 3) is False
        for _ in range(2):
            pm.mark_exercise_attempt("u", "c1", "e1", success=False)
        pm.mark_exercise_attempt("u", "c1", "e1", success=True)
        assert pm.has_exercise_after_attempts("u", 3) is True
        assert pm.has_exercise_after_attempts("u", 4) is False


# ---------------------------------------------------------------------------
# content_renderer
# ---------------------------------------------------------------------------


class TestIsSafeUrl:
    @pytest.mark.parametrize(
        "url,esperado",
        [
            ("", False),
            (None, False),
            ("   ", False),
            ("#ancora", True),
            ("/caminho", True),
            ("./rel", True),
            ("../rel", True),
            ("?q=1", True),
            ("https://exemplo.com", True),
            ("http://exemplo.com", True),
            ("mailto:a@b.com", True),
            ("pagina.html", True),
            ("javascript:alert(1)", False),
            ("vbscript:msgbox", False),
            ("data:text/html;base64,PHNjcmlwdD4=", False),
            (":sem-scheme", False),
            ("ftp://exemplo.com", False),
        ],
    )
    def test_urls(self, url, esperado):
        assert _is_safe_url(url, "href") is esperado


class TestSanitizeHtml:
    def test_vazio(self):
        assert sanitize_html("") == ""
        assert sanitize_html(None) == ""

    def test_tags_perigosas_removidas_com_conteudo(self):
        html = "<p>ok</p><script>alert(1)</script><style>.x{}</style><iframe src='x'>dentro</iframe>"
        resultado = sanitize_html(html)
        assert resultado == "<p>ok</p>"

    def test_drop_aninhado_e_fechamento_divergente(self):
        html = "<form><p>segredo</p></form><p>visivel</p>"
        assert sanitize_html(html) == "<p>visivel</p>"

    def test_tag_desconhecida_preserva_texto(self):
        assert sanitize_html("<custom>texto</custom>") == "texto"

    def test_atributos_perigosos_removidos(self):
        html = '<a href="javascript:alert(1)" onclick="x()" style="color:red" data-x="1" title="t">link</a>'
        resultado = sanitize_html(html)
        assert "javascript" not in resultado
        assert "onclick" not in resultado
        assert "style" not in resultado
        assert "data-x" not in resultado
        assert 'title="t"' in resultado

    def test_atributo_sem_valor_ignorado(self):
        assert sanitize_html("<details open><summary>s</summary></details>") == (
            "<details><summary>s</summary></details>"
        )

    def test_target_blank_ganha_rel_seguro(self):
        resultado = sanitize_html('<a href="https://exemplo.com" target="_blank">x</a>')
        assert 'rel="noopener noreferrer"' in resultado

    def test_target_blank_com_rel_existente_nao_duplica(self):
        resultado = sanitize_html('<a href="https://exemplo.com" target="_blank" rel="nofollow">x</a>')
        assert resultado.count("rel=") == 1
        assert "nofollow" in resultado

    def test_target_invalido_removido_sem_rel(self):
        resultado = sanitize_html('<a href="https://exemplo.com" target="janela">x</a>')
        assert "target" not in resultado
        assert "rel=" not in resultado

    def test_void_e_self_closing(self):
        assert sanitize_html("<p>a<br>b</p><hr><img src='/x.png' alt='x'>") == (
            '<p>a<br />b</p><hr /><img src="/x.png" alt="x" />'
        )
        assert sanitize_html("<br/>") == "<br />"
        assert sanitize_html("<span/>") == "<span />"

    def test_self_closing_drop_e_desconhecida(self):
        assert sanitize_html("<script/><p>ok</p>") == "<p>ok</p>"
        assert sanitize_html("<foo/><p>ok</p>") == "<p>ok</p>"

    def test_entidades_charref_comentario_decl_pi(self):
        html = "<!DOCTYPE html><!-- comentario --><?php echo 1; ?><p>&amp; &#65; 1 &lt; 2</p>"
        resultado = sanitize_html(html)
        assert "comentario" not in resultado
        assert "php" not in resultado
        assert "&amp;" in resultado
        assert "&#65;" in resultado

    def test_entidades_dentro_de_drop_ignoradas(self):
        # <form> (não <script>, cujo conteúdo o parser trata como CDATA)
        assert sanitize_html("<form>&amp;&#65;</form><p>ok</p>") == "<p>ok</p>"

    def test_texto_escapado(self):
        assert sanitize_html("<p>1 < 2 & 3</p>") == "<p>1 &lt; 2 &amp; 3</p>"

    def test_falha_do_parser_fail_closed(self, monkeypatch):
        def explode(self, data):
            raise RuntimeError("boom")

        monkeypatch.setattr(content_renderer._HTMLSanitizer, "feed", explode)
        assert sanitize_html("<p>x</p>") == "&lt;p&gt;x&lt;/p&gt;"


class TestRenderers:
    def test_markdown_basico_e_vazio(self):
        renderer = MarkdownRenderer()
        assert "<strong>negrito</strong>" in renderer.render("**negrito**")
        assert renderer.render("") == ""
        assert renderer.render(None) == ""

    def test_markdown_extensoes_customizadas(self):
        renderer = MarkdownRenderer(extensions=["tables"])
        assert renderer.extensions == ["tables"]
        assert "<table>" in renderer.render("| A |\n|---|\n| B |")

    def test_markdown_erro_fallback_escapado(self, monkeypatch):
        def explode(*args, **kwargs):
            raise RuntimeError("boom")

        monkeypatch.setattr(content_renderer.markdown, "markdown", explode)
        assert MarkdownRenderer().render("<b>x</b>") == "&lt;b&gt;x&lt;/b&gt;"

    def test_plain_text(self):
        renderer = PlainTextRenderer()
        assert renderer.render("") == ""
        assert renderer.render(None) == ""
        assert renderer.render("<b>a</b>\nlinha2") == "&lt;b&gt;a&lt;/b&gt;<br>linha2"

    def test_classe_abstrata(self):
        with pytest.raises(TypeError):
            ContentRenderer()

        class Dummy(ContentRenderer):
            def render(self, content):
                return super().render(content)

        assert Dummy().render("x") is None


class TestFactoryERenderContent:
    def test_formatos_padrao(self):
        assert set(ContentRendererFactory.get_supported_formats()) >= {"markdown", "plain"}
        assert isinstance(ContentRendererFactory.get_renderer("markdown"), MarkdownRenderer)

    def test_formato_desconhecido_levanta(self):
        with pytest.raises(ValueError):
            ContentRendererFactory.get_renderer("inexistente")

    def test_registrar_novo_renderer(self, monkeypatch):
        monkeypatch.setattr(
            ContentRendererFactory, "_renderers", dict(ContentRendererFactory._renderers)
        )
        ContentRendererFactory.register_renderer("maiusculas", PlainTextRenderer())
        assert "maiusculas" in ContentRendererFactory.get_supported_formats()

    def test_render_content(self):
        assert "<strong>x</strong>" in render_content("**x**")
        assert render_content("a\nb", "plain") == "a<br>b"
        # formato desconhecido cai para plain
        assert render_content("<b>x</b>", "desconhecido") == "&lt;b&gt;x&lt;/b&gt;"


# ---------------------------------------------------------------------------
# achievement_manager
# ---------------------------------------------------------------------------


def _conquista(ach_id="a1", condition=None):
    return {
        "id": ach_id,
        "name": f"Conquista {ach_id}",
        "description": "desc",
        "icon": "🏆",
        "unlock_condition": condition or {"type": "lesson_count", "value": 1},
    }


@pytest.fixture
def achievements_dir(tmp_path):
    (tmp_path / "achievements.json").write_text(
        json.dumps({"achievements": [_conquista("a1"), _conquista("a2", {"type": "exercise_count", "value": 5})]}),
        encoding="utf-8",
    )
    return tmp_path


class FakeProgressManager:
    """Stub mínimo do ProgressManager para os testes do AchievementManager."""

    def __init__(self, progress=None, unlock_result=True):
        self._progress = progress or {"achievements": []}
        self._unlock_result = unlock_result

    def get_user_progress(self, user_id):
        return self._progress

    def unlock_achievement(self, user_id, achievement_id):
        if self._unlock_result:
            self._progress.setdefault("achievements", []).append(
                {"id": achievement_id, "unlocked_at": "2026-01-01T00:00:00"}
            )
        return self._unlock_result


class TestAchievementManagerLoad:
    def test_carrega_validas(self, achievements_dir):
        manager = AchievementManager(str(achievements_dir))
        assert [a["id"] for a in manager.get_all_achievements()] == ["a1", "a2"]

    def test_arquivo_inexistente(self, tmp_path):
        assert AchievementManager(str(tmp_path)).achievements == []

    @pytest.mark.parametrize(
        "conteudo",
        [
            "[1, 2]",  # não é dict
            '{"outro": []}',  # sem chave achievements
            '{"achievements": "x"}',  # não é lista
            "{json invalido",
        ],
    )
    def test_formatos_invalidos(self, tmp_path, conteudo):
        (tmp_path / "achievements.json").write_text(conteudo, encoding="utf-8")
        assert AchievementManager(str(tmp_path)).achievements == []

    def test_invalida_filtrada(self, tmp_path):
        dados = {"achievements": [_conquista("ok"), {"id": "ruim"}, _conquista("ok2")]}
        (tmp_path / "achievements.json").write_text(json.dumps(dados), encoding="utf-8")
        manager = AchievementManager(str(tmp_path))
        assert [a["id"] for a in manager.achievements] == ["ok", "ok2"]

    def test_erro_io(self, achievements_dir):
        manager = AchievementManager(str(achievements_dir))
        manager.achievements_file = achievements_dir  # diretório
        assert manager.load_achievements() == []

    def test_injecao_dependencias_e_delegacao(self, achievements_dir):
        class Validator:
            def validate_achievement(self, achievement):
                return achievement["id"] == "a1"

        class Evaluator:
            def evaluate(self, condition, progress_data):
                return True

        manager = AchievementManager(str(achievements_dir), validator=Validator(), evaluator=Evaluator())
        assert [a["id"] for a in manager.achievements] == ["a1"]
        assert manager._validate_achievement({"id": "a2"}) is False
        assert manager._evaluate_condition({}, {}) is True


class TestAchievementManagerUser:
    def test_get_user_achievements(self, achievements_dir):
        manager = AchievementManager(str(achievements_dir))
        fake = FakeProgressManager(
            {"achievements": [{"id": "a2", "unlocked_at": "2026-01-02"}, {"id": "a1", "unlocked_at": "2026-01-01"}]}
        )
        resultado = manager.get_user_achievements("u", fake)
        assert [a["id"] for a in resultado["unlocked"]] == ["a1", "a2"]  # ordenado por data
        assert resultado["locked"] == []
        assert resultado["stats"] == {"total": 2, "unlocked": 2, "percentage": 100.0}

    def test_get_user_achievements_bloqueadas_e_vazio(self, achievements_dir, tmp_path):
        manager = AchievementManager(str(achievements_dir))
        resultado = manager.get_user_achievements("u", FakeProgressManager())
        assert len(resultado["locked"]) == 2
        assert resultado["stats"]["percentage"] == 0.0

        vazio = AchievementManager(str(tmp_path / "sem-arquivo"))
        assert vazio.get_user_achievements("u", FakeProgressManager())["stats"]["percentage"] == 0.0

    def test_unlock(self, achievements_dir):
        manager = AchievementManager(str(achievements_dir))
        fake = FakeProgressManager()
        assert manager.unlock_achievement("u", "inexistente", fake) is False
        assert manager.unlock_achievement("u", "a1", fake) is True
        fake._unlock_result = False
        assert manager.unlock_achievement("u", "a1", fake) is False


class TestAchievementManagerCheckUnlocks:
    def test_desbloqueia_elegivel_e_pula_desbloqueada(self, tmp_path):
        dados = {
            "achievements": [
                _conquista("ja", {"type": "lesson_count", "value": 1}),
                _conquista("nova", {"type": "lesson_count", "value": 1}),
                _conquista("longe", {"type": "lesson_count", "value": 99}),
            ]
        }
        (tmp_path / "achievements.json").write_text(json.dumps(dados), encoding="utf-8")
        manager = AchievementManager(str(tmp_path))
        progress = ProgressManager(str(tmp_path))
        progress.unlock_achievement("u", "ja")
        progress.mark_lesson_complete("u", "c1", "l1")

        novas = manager.check_unlocks("u", progress)
        assert [a["id"] for a in novas] == ["nova"]
        assert novas[0]["unlocked_at"] is not None
        # segunda passada: nada novo (legado delega para check_unlocks)
        assert manager.check_new_achievements("u", progress) == []

    def test_sem_condicao_e_erro_no_avaliador(self, tmp_path):
        sem_condicao = _conquista("sem")
        sem_condicao["unlock_condition"] = None
        dados = {"achievements": [sem_condicao, _conquista("explode")]}
        (tmp_path / "achievements.json").write_text(json.dumps(dados), encoding="utf-8")

        class EvaluatorQueExplode:
            def evaluate(self, condition, progress_data):
                raise RuntimeError("boom")

        # validador permissivo para a conquista sem condição entrar na lista
        class ValidatorPermissivo:
            def validate_achievement(self, achievement):
                return True

        manager = AchievementManager(
            str(tmp_path), validator=ValidatorPermissivo(), evaluator=EvaluatorQueExplode()
        )
        assert manager.check_unlocks("u", FakeProgressManager()) == []

    def test_condicao_ok_mas_unlock_retorna_false(self, achievements_dir):
        manager = AchievementManager(str(achievements_dir))
        fake = FakeProgressManager({"achievements": [], "total_lessons_completed": 10}, unlock_result=False)
        assert manager.check_unlocks("u", fake) == []


class TestAchievementManagerHelpers:
    def test_is_course_complete(self, achievements_dir):
        manager = AchievementManager(str(achievements_dir))
        assert manager._is_course_complete({"courses": {"c": {"completed": True}}}, "c") is True
        assert manager._is_course_complete({"courses": {"c": {"lessons": {}}}}, "c") is False
        assert manager._is_course_complete({}, "c") is False
        completo = {"courses": {"c": {"lessons": {"l1": {"completed": True}, "l2": {"completed": True}}}}}
        assert manager._is_course_complete(completo, "c") is True
        incompleto = {"courses": {"c": {"lessons": {"l1": {"completed": True}, "l2": {"completed": False}}}}}
        assert manager._is_course_complete(incompleto, "c") is False

    def test_are_all_courses_complete(self, achievements_dir):
        manager = AchievementManager(str(achievements_dir))
        todos = {
            "courses": {
                curso: {"completed": True}
                for curso in ("python-basico", "python-intermediario", "python-avancado")
            }
        }
        assert manager._are_all_courses_complete(todos) is True
        del todos["courses"]["python-avancado"]
        assert manager._are_all_courses_complete(todos) is False

    def test_has_exercise_after_attempts(self, achievements_dir):
        manager = AchievementManager(str(achievements_dir))
        dados = {"courses": {"c": {"exercises": {"e": {"completed": True, "attempts": 3}}}}}
        assert manager._has_exercise_after_attempts(dados, 3) is True
        assert manager._has_exercise_after_attempts(dados, 4) is False
        assert manager._has_exercise_after_attempts({}, 1) is False


# ---------------------------------------------------------------------------
# data_migration
# ---------------------------------------------------------------------------


class TestMigrateUserProgress:
    def test_nao_dict(self):
        assert migrate_user_progress("x") == {"users": {}}
        assert migrate_user_progress(None) == {"users": {}}

    def test_sem_users_e_users_invalido(self):
        assert migrate_user_progress({}) == {"users": {}}
        assert migrate_user_progress({"users": "x"}) == {"users": {}}

    def test_usuario_nao_dict_pulado(self):
        dados = {"users": {"u": "lixo"}}
        assert migrate_user_progress(dados)["users"]["u"] == "lixo"

    def test_adiciona_campos_faltantes_preservando_dados(self):
        dados = {"users": {"u": {"total_lessons_completed": 3}}}
        migrado = migrate_user_progress(dados)["users"]["u"]
        assert migrado["total_lessons_completed"] == 3
        assert migrado["achievements"] == []
        assert migrado["achievement_stats"] == {
            "perfect_exercises_count": 0,
            "lessons_in_day": 0,
            "last_activity_date": None,
        }

    def test_campos_invalidos_reinicializados(self):
        dados = {"users": {"u": {"achievements": "x", "achievement_stats": "y"}}}
        migrado = migrate_user_progress(dados)["users"]["u"]
        assert migrado["achievements"] == []
        assert migrado["achievement_stats"]["lessons_in_day"] == 0

    def test_stats_parcial_completa_subcampos(self):
        dados = {
            "users": {
                "u": {"achievements": [{"id": "a"}], "achievement_stats": {"perfect_exercises_count": 2}}
            }
        }
        migrado = migrate_user_progress(dados)["users"]["u"]
        assert migrado["achievements"] == [{"id": "a"}]
        assert migrado["achievement_stats"] == {
            "perfect_exercises_count": 2,
            "lessons_in_day": 0,
            "last_activity_date": None,
        }

        # stats vazio: todos os subcampos são criados
        dados = {"users": {"u": {"achievements": [], "achievement_stats": {}}}}
        migrado = migrate_user_progress(dados)["users"]["u"]
        assert migrado["achievement_stats"] == {
            "perfect_exercises_count": 0,
            "lessons_in_day": 0,
            "last_activity_date": None,
        }


class TestMigrateFileEMain:
    def test_arquivo_inexistente(self, tmp_path):
        assert migrate_file(str(tmp_path / "nada.json")) is False

    def test_sucesso_com_backup(self, tmp_path):
        arquivo = tmp_path / "user_progress.json"
        arquivo.write_text(json.dumps({"users": {"u": {}}}), encoding="utf-8")
        assert migrate_file(str(arquivo)) is True
        assert (tmp_path / "user_progress.json.backup").exists()
        migrado = json.loads(arquivo.read_text(encoding="utf-8"))
        assert migrado["users"]["u"]["achievements"] == []

    def test_sucesso_sem_backup(self, tmp_path):
        arquivo = tmp_path / "user_progress.json"
        arquivo.write_text(json.dumps({"users": {}}), encoding="utf-8")
        assert migrate_file(str(arquivo), create_backup=False) is True
        assert not (tmp_path / "user_progress.json.backup").exists()

    def test_json_invalido(self, tmp_path):
        arquivo = tmp_path / "user_progress.json"
        arquivo.write_text("{invalido", encoding="utf-8")
        assert migrate_file(str(arquivo)) is False

    def test_erro_io(self, tmp_path):
        assert migrate_file(str(tmp_path)) is False  # diretório

    def test_erro_inesperado(self, tmp_path, monkeypatch):
        arquivo = tmp_path / "user_progress.json"
        arquivo.write_text(json.dumps({"users": {}}), encoding="utf-8")

        def explode(*args, **kwargs):
            raise RuntimeError("boom")

        monkeypatch.setattr(data_migration.shutil, "copy2", explode)
        assert migrate_file(str(arquivo)) is False

    def test_main_com_argumento_sucesso_e_falha(self, tmp_path, monkeypatch):
        arquivo = tmp_path / "user_progress.json"
        arquivo.write_text(json.dumps({"users": {}}), encoding="utf-8")
        monkeypatch.setattr(sys, "argv", ["data_migration", str(arquivo)])
        with pytest.raises(SystemExit) as exc:
            migration_main()
        assert exc.value.code == 0

        monkeypatch.setattr(sys, "argv", ["data_migration", str(tmp_path / "nada.json")])
        with pytest.raises(SystemExit) as exc:
            migration_main()
        assert exc.value.code == 1

    def test_main_caminho_padrao(self, monkeypatch):
        monkeypatch.setattr(sys, "argv", ["data_migration"])
        monkeypatch.setattr(data_migration, "migrate_file", lambda path: True)
        with pytest.raises(SystemExit) as exc:
            migration_main()
        assert exc.value.code == 0


# ---------------------------------------------------------------------------
# code_executor
# ---------------------------------------------------------------------------


class TestExecuteCode:
    def test_sucesso_stdout_e_stderr(self):
        resultado = execute_code("import sys; print('oi'); print('aviso', file=sys.stderr)")
        assert resultado == {"returncode": 0, "stdout": "oi\n", "stderr": "aviso\n", "error_type": None}

    def test_globals_fornecidos_e_name_preservado(self):
        escopo = {"__name__": "meu_modulo", "x": 41}
        resultado = execute_code("print(__name__, x + 1); y = 7", escopo)
        assert resultado["stdout"] == "meu_modulo 42\n"
        assert escopo["y"] == 7

    def test_name_padrao_executor(self):
        assert execute_code("print(__name__)")["stdout"] == "__executor__\n"

    def test_erro_runtime(self):
        resultado = execute_code("raise ValueError('falhou')")
        assert resultado["returncode"] == 1
        assert resultado["error_type"] == "ValueError"
        assert resultado["stderr"] == "ValueError: falhou"
        assert resultado["stdout"] == ""

    def test_erro_sintaxe(self):
        resultado = execute_code("def quebrado(:")
        assert resultado["returncode"] == 1
        assert resultado["error_type"] == "SyntaxError"


class TestExecuteTest:
    def test_sucesso(self):
        resultado = execute_test("print('ok'); assert 1 == 1")
        assert resultado == {"returncode": 0, "stdout": "ok\n", "stderr": ""}

    def test_falha_assert(self):
        resultado = execute_test("print('antes'); assert 1 == 2, 'um nao e dois'")
        assert resultado["returncode"] == 1
        assert resultado["stdout"] == "antes\n"
        assert resultado["stderr"] == "Teste falhou: um nao e dois"

    def test_erro_generico(self):
        resultado = execute_test("raise RuntimeError('boom')")
        assert resultado["returncode"] == 1
        assert resultado["stderr"] == "Erro ao executar teste: boom"

    def test_namespace_fornecido(self):
        namespace = {"valor": 10}
        resultado = execute_test("assert valor == 10; print(__name__)", namespace)
        assert resultado["returncode"] == 0
        assert resultado["stdout"] == "__main__\n"


# ---------------------------------------------------------------------------
# condition_evaluator
# ---------------------------------------------------------------------------


class TestEvaluatorsIndividuais:
    def test_protocolo(self):
        assert ConditionEvaluatorStrategy.evaluate(object(), {}, {}) is None

    def test_lesson_count(self):
        evaluator = LessonCountEvaluator()
        assert evaluator.evaluate({"value": 2}, {"total_lessons_completed": 2}) is True
        assert evaluator.evaluate({"value": 3}, {"total_lessons_completed": 2}) is False
        assert evaluator.evaluate({}, {}) is True  # defaults 0 >= 0

    def test_exercise_count(self):
        evaluator = ExerciseCountEvaluator()
        assert evaluator.evaluate({"value": 1}, {"total_exercises_completed": 5}) is True
        assert evaluator.evaluate({"value": 6}, {"total_exercises_completed": 5}) is False

    def test_perfect_exercises(self):
        evaluator = PerfectExercisesEvaluator()
        dados = {"achievement_stats": {"perfect_exercises_count": 3}}
        assert evaluator.evaluate({"value": 3}, dados) is True
        assert evaluator.evaluate({"value": 4}, dados) is False
        assert evaluator.evaluate({"value": 1}, {}) is False

    def test_lessons_in_day(self):
        evaluator = LessonsInDayEvaluator()
        dados = {"achievement_stats": {"lessons_in_day": 2}}
        assert evaluator.evaluate({"value": 2}, dados) is True
        assert evaluator.evaluate({"value": 3}, dados) is False

    def test_course_complete(self):
        evaluator = CourseCompleteEvaluator()
        condicao = {"course_id": "c"}
        assert evaluator.evaluate(condicao, {"courses": {"c": {"completed": True}}}) is True
        assert evaluator.evaluate(condicao, {"courses": {"c": {"lessons": {}}}}) is False
        completo = {"courses": {"c": {"lessons": {"l": {"completed": True}}}}}
        assert evaluator.evaluate(condicao, completo) is True
        incompleto = {"courses": {"c": {"lessons": {"l": {"completed": False}}}}}
        assert evaluator.evaluate(condicao, incompleto) is False
        assert evaluator.evaluate({}, {}) is False

    def test_all_courses_complete(self):
        evaluator = AllCoursesCompleteEvaluator()
        todos = {
            "courses": {
                curso: {"completed": True}
                for curso in ("python-basico", "python-intermediario", "python-avancado")
            }
        }
        assert evaluator.evaluate({}, todos) is True
        assert evaluator.evaluate({}, {"courses": {}}) is False

    def test_exercise_after_attempts(self):
        evaluator = ExerciseAfterAttemptsEvaluator()
        dados = {"courses": {"c": {"exercises": {"e": {"completed": True, "attempts": 3}}}}}
        assert evaluator.evaluate({"value": 3}, dados) is True
        assert evaluator.evaluate({"value": 4}, dados) is False
        assert evaluator.evaluate({"value": 1}, {}) is False


class TestConditionEvaluator:
    def test_tipos_conhecidos(self):
        evaluator = ConditionEvaluator()
        assert evaluator.evaluate({"type": "lesson_count", "value": 1}, {"total_lessons_completed": 1}) is True
        assert evaluator.evaluate({"type": "course_complete", "course_id": "c"}, {}) is False

    def test_tipo_desconhecido_e_ausente(self):
        evaluator = ConditionEvaluator()
        assert evaluator.evaluate({"type": "desconhecido"}, {}) is False
        assert evaluator.evaluate({}, {}) is False

    def test_erro_na_estrategia_retorna_false(self):
        evaluator = ConditionEvaluator()

        class Explode:
            def evaluate(self, condition, progress_data):
                raise RuntimeError("boom")

        evaluator.register_strategy("explode", Explode())
        assert evaluator.evaluate({"type": "explode"}, {}) is False

    def test_registrar_estrategia_customizada(self):
        evaluator = ConditionEvaluator()

        class Sempre:
            def evaluate(self, condition, progress_data):
                return True

        evaluator.register_strategy("sempre", Sempre())
        assert evaluator.evaluate({"type": "sempre"}, {}) is True


# ---------------------------------------------------------------------------
# condition_validator
# ---------------------------------------------------------------------------


class TestConditionValidator:
    @pytest.mark.parametrize(
        "condicao",
        [
            {"type": "lesson_count", "value": 1},
            {"type": "exercise_count", "value": 1.5},
            {"type": "perfect_exercises", "value": 1},
            {"type": "lessons_in_day", "value": 1},
            {"type": "exercise_after_attempts", "value": 3},
            {"type": "course_complete", "course_id": "python-basico"},
            {"type": "all_courses_complete"},
        ],
    )
    def test_condicoes_validas(self, condicao):
        assert ConditionValidator.validate_condition(condicao, "a1") is True

    @pytest.mark.parametrize(
        "condicao",
        [
            "nao-dict",
            None,
            {},  # sem type
            {"type": "desconhecido"},
            {"type": "lesson_count"},  # sem value
            {"type": "lesson_count", "value": "um"},  # value não numérico
            {"type": "course_complete"},  # sem course_id
        ],
    )
    def test_condicoes_invalidas(self, condicao):
        assert ConditionValidator.validate_condition(condicao) is False


class TestAchievementValidator:
    def test_valida(self):
        assert AchievementValidator.validate_achievement(_conquista()) is True

    def test_nao_dict(self):
        assert AchievementValidator.validate_achievement("x") is False
        assert AchievementValidator.validate_achievement(None) is False

    def test_campos_faltando(self):
        conquista = _conquista()
        del conquista["icon"]
        assert AchievementValidator.validate_achievement(conquista) is False

    def test_campos_vazios(self):
        conquista = _conquista()
        conquista["name"] = ""
        assert AchievementValidator.validate_achievement(conquista) is False

    def test_condicao_invalida(self):
        conquista = _conquista(condition={"type": "desconhecido"})
        assert AchievementValidator.validate_achievement(conquista) is False
