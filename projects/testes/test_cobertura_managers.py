"""Testes de cobertura para course_manager, content_analyzer, exercise_manager e lesson_manager.

Usa apenas dados sintéticos em ``tmp_path``; nenhum arquivo real de ``projects/data``
é lido ou escrito (``DATA_DIR``/``BASE_DIR`` são redirecionados via ``monkeypatch``,
sobrescrevendo o patch do ``conftest.py``).
"""

import json
import uuid

import pytest

from projects import content_analyzer, exercise_manager, lesson_manager
from projects.course_manager import CourseManager
from projects.exercise_manager import ExerciseManager, get_exercise_by_id
from projects.lesson_manager import LessonManager


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    return path


# ---------------------------------------------------------------------------
# CourseManager
# ---------------------------------------------------------------------------


@pytest.fixture
def cm_dir(tmp_path):
    return tmp_path / "cm-data"


@pytest.fixture
def cm(cm_dir):
    """CourseManager sobre diretório ainda inexistente (criado pelo __init__)."""
    return CourseManager(str(cm_dir))


@pytest.fixture
def cm_seeded(cm_dir):
    write_json(
        cm_dir / "courses.json",
        [
            {
                "id": "curso-a",
                "name": "Curso A",
                "level": "Básico",
                "lessons_file": "curso-a/lessons.json",
                "exercises_file": "curso-a/exercises.json",
            },
            {"id": 42, "name": "Curso Numérico"},
        ],
    )
    return CourseManager(str(cm_dir))


class TestCourseManagerInitLoad:
    def test_init_cria_diretorio_e_arquivo_vazio(self, cm, cm_dir):
        assert cm.data_dir == cm_dir
        assert cm.courses_file == cm_dir / "courses.json"
        assert cm.courses == []
        assert json.loads(cm.courses_file.read_text(encoding="utf-8")) == []

    def test_init_diretorio_existente_sem_arquivo(self, cm_dir):
        cm_dir.mkdir(parents=True)
        manager = CourseManager(str(cm_dir))
        assert manager.courses == []
        assert manager.courses_file.exists()

    def test_init_carrega_cursos_existentes(self, cm_seeded):
        assert [c["name"] for c in cm_seeded.get_courses()] == ["Curso A", "Curso Numérico"]

    def test_init_data_dir_eh_arquivo_registra_erro_sem_levantar(self, tmp_path):
        bloqueio = tmp_path / "bloqueio"
        bloqueio.write_text("não é diretório", encoding="utf-8")
        manager = CourseManager(str(bloqueio))  # _ensure captura OSError; _load retorna []
        assert manager.courses == []

    def test_load_arquivo_ausente(self, cm):
        cm.courses_file.unlink()
        assert cm._load_courses() == []

    def test_load_json_invalido(self, cm):
        cm.courses_file.write_text("{invalido", encoding="utf-8")
        assert cm._load_courses() == []

    def test_load_json_nao_lista(self, cm):
        write_json(cm.courses_file, {"id": "x"})
        assert cm._load_courses() == []

    def test_load_erro_io_arquivo_eh_diretorio(self, cm, tmp_path):
        diretorio = tmp_path / "como-diretorio"
        diretorio.mkdir()
        cm.courses_file = diretorio
        assert cm._load_courses() == []


class TestCourseManagerSave:
    def test_save_persiste_em_disco(self, cm):
        cm.courses = [{"id": "novo", "name": "Novo"}]
        cm._save_courses()
        assert json.loads(cm.courses_file.read_text(encoding="utf-8")) == cm.courses

    def test_save_erro_io_nao_levanta(self, cm, tmp_path):
        cm.courses_file = tmp_path / "inexistente" / "courses.json"
        cm._save_courses()  # apenas loga

    def test_save_erro_tipo_nao_serializavel_nao_levanta(self, cm):
        cm.courses = [{"id": "x", "obj": object()}]
        cm._save_courses()  # TypeError capturado


class TestCourseManagerGet:
    @pytest.mark.parametrize("course_id", [None, ""])
    def test_get_by_id_vazio(self, cm_seeded, course_id):
        assert cm_seeded.get_course_by_id(course_id) is None

    def test_get_by_id_encontrado(self, cm_seeded):
        assert cm_seeded.get_course_by_id("curso-a")["name"] == "Curso A"

    def test_get_by_id_compara_como_string(self, cm_seeded):
        assert cm_seeded.get_course_by_id("42")["name"] == "Curso Numérico"
        assert cm_seeded.get_course_by_id(42)["name"] == "Curso Numérico"

    def test_get_by_id_nao_encontrado(self, cm_seeded):
        assert cm_seeded.get_course_by_id("fantasma") is None

    def test_get_by_id_lista_vazia(self, cm):
        assert cm.get_course_by_id("qualquer") is None


class TestCourseManagerAdd:
    @pytest.mark.parametrize("dados", [None, "texto", [("id", "x")], 123])
    def test_add_dados_nao_dict(self, cm, dados):
        assert cm.add_course(dados) is None
        assert cm.courses == []

    def test_add_sem_id_gera_uuid_e_cria_arquivos(self, cm, cm_dir):
        curso = cm.add_course({"name": "Sem ID", "level": "Básico"})
        uuid.UUID(curso["id"])  # levanta se não for UUID válido
        assert curso["lessons_file"] == f"{curso['id']}/lessons.json"
        assert curso["exercises_file"] == f"{curso['id']}/exercises.json"
        assert json.loads((cm_dir / curso["lessons_file"]).read_text(encoding="utf-8")) == []
        assert json.loads((cm_dir / curso["exercises_file"]).read_text(encoding="utf-8")) == []
        # persistido em courses.json
        assert json.loads(cm.courses_file.read_text(encoding="utf-8"))[0]["id"] == curso["id"]

    def test_add_com_id_numerico_converte_para_string(self, cm):
        curso = cm.add_course({"id": 7, "name": "Sete"})
        assert curso["id"] == "7"
        assert cm.get_course_by_id(7) is curso

    def test_add_id_duplicado_retorna_none(self, cm_seeded):
        assert cm_seeded.add_course({"id": "curso-a", "name": "Cópia"}) is None
        assert len(cm_seeded.courses) == 2

    def test_add_caminhos_customizados_preserva_arquivos_existentes(self, cm, cm_dir):
        write_json(cm_dir / "custom" / "licoes.json", [{"id": "l1"}])
        write_json(cm_dir / "custom" / "exercicios.json", [{"id": "e1"}])
        curso = cm.add_course(
            {
                "id": "custom",
                "name": "Custom",
                "lessons_file": "custom/licoes.json",
                "exercises_file": "custom/exercicios.json",
            }
        )
        assert curso["lessons_file"] == "custom/licoes.json"
        # arquivos pré-existentes não são sobrescritos
        assert json.loads((cm_dir / "custom" / "licoes.json").read_text(encoding="utf-8")) == [{"id": "l1"}]

    def test_add_erro_io_ao_criar_arquivos_retorna_none(self, cm, cm_dir):
        (cm_dir / "bloqueio").write_text("arquivo, não diretório", encoding="utf-8")
        resultado = cm.add_course(
            {"id": "falha", "name": "Falha", "lessons_file": "bloqueio/lessons.json"}
        )
        assert resultado is None
        assert cm.courses == []


class TestCourseManagerUpdate:
    @pytest.mark.parametrize(
        "course_id,dados",
        [(None, {"name": "X"}), ("", {"name": "X"}), ("curso-a", "não-dict"), ("curso-a", None)],
    )
    def test_update_argumentos_invalidos(self, cm_seeded, course_id, dados):
        assert cm_seeded.update_course(course_id, dados) is None

    def test_update_nao_encontrado(self, cm_seeded):
        assert cm_seeded.update_course("fantasma", {"name": "X"}) is None

    def test_update_sucesso_preserva_arquivos_originais(self, cm_seeded):
        atualizado = cm_seeded.update_course("curso-a", {"name": "Curso A2", "level": "Médio"})
        assert atualizado["name"] == "Curso A2"
        assert atualizado["lessons_file"] == "curso-a/lessons.json"
        assert atualizado["exercises_file"] == "curso-a/exercises.json"
        persistido = json.loads(cm_seeded.courses_file.read_text(encoding="utf-8"))
        assert persistido[0]["name"] == "Curso A2"

    def test_update_tentativa_de_trocar_id_eh_ignorada(self, cm_seeded):
        dados = {"id": "outro-id", "name": "Renomeado"}
        atualizado = cm_seeded.update_course("curso-a", dados)
        assert atualizado["id"] == "curso-a"
        assert atualizado["name"] == "Renomeado"
        assert "id" not in dados  # chave removida dos dados de entrada

    def test_update_com_novos_caminhos_de_arquivo(self, cm_seeded):
        atualizado = cm_seeded.update_course(
            "curso-a",
            {"lessons_file": "novo/lessons.json", "exercises_file": "novo/exercises.json"},
        )
        assert atualizado["lessons_file"] == "novo/lessons.json"
        assert atualizado["exercises_file"] == "novo/exercises.json"

    def test_update_curso_sem_arquivos_originais(self, cm_seeded):
        # Curso 42 não tem lessons_file/exercises_file: originais são None.
        atualizado = cm_seeded.update_course(42, {"name": "Numérico 2"})
        assert atualizado["name"] == "Numérico 2"
        assert "lessons_file" not in atualizado


class TestCourseManagerDelete:
    @pytest.mark.parametrize("course_id", [None, ""])
    def test_delete_id_vazio(self, cm_seeded, course_id):
        assert cm_seeded.delete_course(course_id) is False

    def test_delete_nao_encontrado(self, cm_seeded):
        assert cm_seeded.delete_course("fantasma") is False
        assert len(cm_seeded.courses) == 2

    def test_delete_sucesso_e_persiste(self, cm_seeded):
        assert cm_seeded.delete_course("curso-a") is True
        assert [c["id"] for c in cm_seeded.courses] == [42]
        persistido = json.loads(cm_seeded.courses_file.read_text(encoding="utf-8"))
        assert [c["id"] for c in persistido] == [42]

    def test_delete_por_id_numerico(self, cm_seeded):
        assert cm_seeded.delete_course(42) is True
        assert cm_seeded.get_course_by_id(42) is None


# ---------------------------------------------------------------------------
# content_analyzer
# ---------------------------------------------------------------------------


@pytest.fixture
def analyzer_dirs(tmp_path, monkeypatch):
    base = tmp_path / "analyzer"
    data = base / "data"
    data.mkdir(parents=True)
    monkeypatch.setattr(content_analyzer, "BASE_DIR", str(base))
    monkeypatch.setattr(content_analyzer, "DATA_DIR", str(data))
    return base, data


def read_report(base):
    return (base / "content_coverage_report.txt").read_text(encoding="utf-8")


class TestContentAnalyzer:
    def test_load_json(self, tmp_path):
        caminho = write_json(tmp_path / "x.json", [{"id": 1}])
        assert content_analyzer.load_json(str(caminho)) == [{"id": 1}]

    def test_courses_json_ausente_retorna_sem_relatorio(self, analyzer_dirs, capsys):
        base, _ = analyzer_dirs
        assert content_analyzer.analyze_course_content() is None
        assert "courses.json not found" in capsys.readouterr().out
        assert not (base / "content_coverage_report.txt").exists()

    def test_curso_sem_caminhos_de_arquivo(self, analyzer_dirs, capsys):
        base, data = analyzer_dirs
        write_json(data / "courses.json", [{"id": "c1", "name": "Sem Arquivos"}])
        content_analyzer.analyze_course_content()
        assert "Skipping: Missing lesson or exercise file path." in capsys.readouterr().out
        assert "ERROR: Missing file paths configuration." in read_report(base)

    def test_arquivo_de_licoes_ausente(self, analyzer_dirs):
        base, data = analyzer_dirs
        write_json(
            data / "courses.json",
            [{"id": "c1", "name": "C1", "lessons_file": "c1/lessons.json", "exercises_file": "c1/exercises.json"}],
        )
        content_analyzer.analyze_course_content()
        assert "ERROR: Lessons file not found: c1/lessons.json" in read_report(base)

    def test_arquivo_de_exercicios_ausente(self, analyzer_dirs):
        base, data = analyzer_dirs
        write_json(
            data / "courses.json",
            [{"id": "c1", "name": "C1", "lessons_file": "c1/lessons.json", "exercises_file": "c1/exercises.json"}],
        )
        write_json(data / "c1" / "lessons.json", [{"id": "l1", "title": "Lição 1"}])
        content_analyzer.analyze_course_content()
        assert "ERROR: Exercises file not found: c1/exercises.json" in read_report(base)

    def test_analise_completa_com_gaps_e_orfaos(self, analyzer_dirs, capsys):
        base, data = analyzer_dirs
        write_json(
            data / "courses.json",
            [
                {
                    "id": "com-gaps",
                    "name": "Com Gaps",
                    "lessons_file": "com-gaps/lessons.json",
                    "exercises_file": "com-gaps/exercises.json",
                },
                {
                    "id": "completo",
                    "name": "Completo",
                    "lessons_file": "completo/lessons.json",
                    "exercises_file": "completo/exercises.json",
                },
            ],
        )
        # l2 sem título -> "Unknown Title"; ex-orfao aponta para lição inexistente.
        write_json(
            data / "com-gaps" / "lessons.json",
            [{"id": "l1", "title": "Lição 1"}, {"id": "l2"}],
        )
        write_json(
            data / "com-gaps" / "exercises.json",
            [
                {"id": "ex1", "lesson_id": "l1"},
                {"id": "ex-orfao", "lesson_id": "licao-fantasma"},
            ],
        )
        write_json(data / "completo" / "lessons.json", [{"id": "l9", "title": "Lição 9"}])
        write_json(data / "completo" / "exercises.json", [{"id": "ex9", "lesson_id": "l9"}])

        content_analyzer.analyze_course_content()

        relatorio = read_report(base)
        assert "# Analysis for Course: Com Gaps (com-gaps)" in relatorio
        assert "Total Lessons: 2" in relatorio
        assert "Total Exercises: 2" in relatorio
        assert "Coverage: 1/2 lessons have at least one exercise (50.0%)" in relatorio
        assert "WARNING: 1 Orphaned Exercises" in relatorio
        assert "- ex-orfao" in relatorio
        assert "GAPS: 1 Lessons have NO exercises:" in relatorio
        assert "- [l2] Unknown Title" in relatorio
        # curso completo: sem órfãos e sem gaps
        assert "No orphaned exercises found." in relatorio
        assert "All lessons have at least one exercise." in relatorio
        assert "Analysis complete." in capsys.readouterr().out


# ---------------------------------------------------------------------------
# ExerciseManager / get_exercise_by_id
# ---------------------------------------------------------------------------


@pytest.fixture
def exercise_data(tmp_path, monkeypatch):
    data = tmp_path / "exercise-data"
    data.mkdir()
    monkeypatch.setattr(exercise_manager, "DATA_DIR", data)
    return data


class TestExerciseManager:
    @pytest.mark.parametrize("caminho", [None, ""])
    def test_caminho_vazio(self, exercise_data, caminho):
        assert ExerciseManager().load_exercises_from_file(caminho) == []

    def test_arquivo_ausente(self, exercise_data):
        assert ExerciseManager().load_exercises_from_file("nada/exercises.json") == []

    def test_caminho_eh_diretorio(self, exercise_data):
        (exercise_data / "pasta").mkdir()
        assert ExerciseManager().load_exercises_from_file("pasta") == []

    def test_carrega_lista_valida(self, exercise_data):
        exercicios = [{"id": "ex1", "lesson_id": "l1"}]
        write_json(exercise_data / "curso" / "exercises.json", exercicios)
        assert ExerciseManager().load_exercises_from_file("curso/exercises.json") == exercicios

    def test_json_nao_lista(self, exercise_data):
        write_json(exercise_data / "curso" / "exercises.json", {"id": "ex1"})
        assert ExerciseManager().load_exercises_from_file("curso/exercises.json") == []

    def test_json_invalido(self, exercise_data):
        caminho = exercise_data / "curso" / "exercises.json"
        caminho.parent.mkdir(parents=True)
        caminho.write_text("{invalido", encoding="utf-8")
        assert ExerciseManager().load_exercises_from_file("curso/exercises.json") == []

    def test_erro_io_na_leitura(self, exercise_data, monkeypatch):
        write_json(exercise_data / "curso" / "exercises.json", [{"id": "ex1"}])

        def open_que_falha(*args, **kwargs):
            raise OSError("disco indisponível")

        monkeypatch.setattr("builtins.open", open_que_falha)
        assert ExerciseManager().load_exercises_from_file("curso/exercises.json") == []

    def test_erro_inesperado_na_leitura(self, exercise_data, monkeypatch):
        write_json(exercise_data / "curso" / "exercises.json", [{"id": "ex1"}])

        def load_que_falha(*args, **kwargs):
            raise RuntimeError("inesperado")

        monkeypatch.setattr(exercise_manager.json, "load", load_que_falha)
        assert ExerciseManager().load_exercises_from_file("curso/exercises.json") == []


class TestGetExerciseById:
    @pytest.mark.parametrize("course_id", [None, ""])
    def test_sem_course_id(self, exercise_data, course_id):
        assert get_exercise_by_id("ex1", course_id) is None

    def test_curso_sem_exercicios(self, exercise_data):
        assert get_exercise_by_id("ex1", "curso-fantasma") is None

    def test_encontrado_ignorando_itens_nao_dict(self, exercise_data):
        write_json(
            exercise_data / "curso" / "exercises.json",
            ["lixo", {"id": 5, "title": "Cinco"}, {"id": "ex2", "title": "Dois"}],
        )
        assert get_exercise_by_id("5", "curso")["title"] == "Cinco"
        assert get_exercise_by_id("ex2", "curso")["title"] == "Dois"

    def test_nao_encontrado(self, exercise_data):
        write_json(exercise_data / "curso" / "exercises.json", [{"id": "ex1"}])
        assert get_exercise_by_id("fantasma", "curso") is None


# ---------------------------------------------------------------------------
# LessonManager
# ---------------------------------------------------------------------------


@pytest.fixture
def lesson_data(tmp_path, monkeypatch):
    data = tmp_path / "lesson-data"
    data.mkdir()
    monkeypatch.setattr(lesson_manager, "DATA_DIR", data)
    return data


class TestLessonManager:
    @pytest.mark.parametrize("caminho", [None, ""])
    def test_caminho_vazio(self, lesson_data, caminho):
        assert LessonManager().load_lessons_from_file(caminho) == []

    def test_arquivo_ausente(self, lesson_data):
        assert LessonManager().load_lessons_from_file("nada/lessons.json") == []

    def test_caminho_eh_diretorio(self, lesson_data):
        (lesson_data / "pasta").mkdir()
        assert LessonManager().load_lessons_from_file("pasta") == []

    def test_carrega_lista_valida(self, lesson_data):
        licoes = [{"id": "l1", "title": "Lição 1"}]
        write_json(lesson_data / "curso" / "lessons.json", licoes)
        assert LessonManager().load_lessons_from_file("curso/lessons.json") == licoes

    def test_json_nao_lista(self, lesson_data):
        write_json(lesson_data / "curso" / "lessons.json", {"id": "l1"})
        assert LessonManager().load_lessons_from_file("curso/lessons.json") == []

    def test_json_invalido(self, lesson_data):
        caminho = lesson_data / "curso" / "lessons.json"
        caminho.parent.mkdir(parents=True)
        caminho.write_text("{invalido", encoding="utf-8")
        assert LessonManager().load_lessons_from_file("curso/lessons.json") == []

    def test_erro_io_na_leitura(self, lesson_data, monkeypatch):
        write_json(lesson_data / "curso" / "lessons.json", [{"id": "l1"}])

        def open_que_falha(*args, **kwargs):
            raise OSError("disco indisponível")

        monkeypatch.setattr("builtins.open", open_que_falha)
        assert LessonManager().load_lessons_from_file("curso/lessons.json") == []

    def test_erro_inesperado_na_leitura(self, lesson_data, monkeypatch):
        write_json(lesson_data / "curso" / "lessons.json", [{"id": "l1"}])

        def load_que_falha(*args, **kwargs):
            raise RuntimeError("inesperado")

        monkeypatch.setattr(lesson_manager.json, "load", load_que_falha)
        assert LessonManager().load_lessons_from_file("curso/lessons.json") == []
