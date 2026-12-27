import argparse
import sys
import os
import math as _math
from typing import Callable
from src.logic.method import bisection_method
from src.models.segment import Segment
from src.core.exception import arguments_exception, operation_exception


class CLI:
    """Command-line interface for the bisection extrema finder."""

    def __init__(self) -> None:
        self.__parser = self.__build_parser()

    def __build_parser(self) -> argparse.ArgumentParser:
        parser = argparse.ArgumentParser(
            prog="bisection_extrema",
            description="Find extrema of a mathematical function "
                        "on a segment using the bisection method.",
            add_help=False,
        )

        parser.add_argument(
            "-h", "--help",
            action="store_true",
            dest="help",
            help="Show this help message and exit",
        )
        parser.add_argument(
            "-f", "--file",
            type=str,
            dest="file",
            default=None,
            metavar="PATH",
            help="Path to a .txt file. Each non-empty line: "
                 "'function<TAB>a<TAB>b<TAB>eps<TAB>h'. "
                 "Lines starting with '#' are ignored.",
        )
        parser.add_argument(
            "-fn", "--function",
            type=str,
            dest="function",
            default=None,
            metavar="EXPR",
            help="Mathematical function expression (e.g. 'x**2 - 4*x'). "
                 "Can only be used together with --a/--b.",
        )
        parser.add_argument(
            "--a",
            type=float,
            dest="a",
            default=None,
            metavar="A",
            help="Left endpoint of the segment (only for -fn mode)",
        )
        parser.add_argument(
            "--b",
            type=float,
            dest="b",
            default=None,
            metavar="B",
            help="Right endpoint of the segment (only for -fn mode)",
        )
        parser.add_argument(
            "--eps",
            type=float,
            dest="eps",
            default=None,
            metavar="EPS",
            help="Accuracy (default for -fn mode: 1e-6)",
        )
        parser.add_argument(
            "--h",
            type=float,
            dest="h",
            default=None,
            metavar="H",
            help="Step for the central difference derivative "
                 "(default for -fn mode: 1e-5)",
        )
        parser.add_argument(
            "-o", "--output",
            type=str,
            dest="output",
            default=None,
            metavar="PATH",
            help="Path to a .txt file where results will be written. "
                 "Header is similar to the input tasks file format.",
        )
        return parser

    def __print_help(self) -> None:
        self.__parser.print_help()

    def __validate_args(self, args: argparse.Namespace) -> None:
        if args.file is not None and args.function is not None:
            raise arguments_exception(
                "-f / -fn",
                "Flags -f and -fn cannot be used together. "
                "Choose either a file or a function expression.",
            )

        if args.file is None and args.function is None:
            raise arguments_exception(
                "-f / -fn",
                "One of the flags -f or -fn is required. "
                "Use -h to see the help message.",
            )

        if args.file is not None:
            if not os.path.isfile(args.file):
                raise arguments_exception("-f", f"File not found: {args.file}")
            if not args.file.lower().endswith(".txt"):
                raise arguments_exception(
                    "-f", f"File must have .txt extension: {args.file}"
                )
            if args.a is not None or args.b is not None:
                raise arguments_exception(
                    "--a / --b",
                    "In file mode (-f) segment endpoints are read from the file. "
                    "Do not pass --a/--b on the command line.",
                )
            if args.eps is not None or args.h is not None:
                raise arguments_exception(
                    "--eps / --h",
                    "In file mode (-f) eps and h are read from the file. "
                    "Do not pass --eps/--h on the command line.",
                )

        if args.function is not None:
            if args.a is None or args.b is None:
                raise arguments_exception(
                    "--a / --b",
                    "Both segment endpoints --a and --b must be provided "
                    "when using -fn.",
                )
            if args.a >= args.b:
                raise arguments_exception(
                    "--a / --b", "--a must be strictly less than --b."
                )
            if args.eps is not None and args.eps <= 0:
                raise arguments_exception("--eps", "--eps must be positive.")
            if args.h is not None and args.h <= 0:
                raise arguments_exception("--h", "--h must be positive.")

    def __build_function_from_expression(
        self, expr: str
    ) -> Callable[[int | float], float]:
        safe_names = {
            "x": None,
            "abs": abs,
            "min": min,
            "max": max,
            "pow": pow,
            "round": round,
        }
        for name in dir(_math):
            if not name.startswith("_"):
                safe_names[name] = getattr(_math, name)

        try:
            compiled = compile(expr, "<function>", "eval")
        except SyntaxError as exc:
            raise arguments_exception(
                "-fn", f"Invalid function expression '{expr}': {exc}"
            )

        def fn(x_value):
            local_scope = dict(safe_names)
            local_scope["x"] = x_value
            try:
                return float(eval(compiled, {"__builtins__": {}}, local_scope))
            except Exception as exc:
                raise operation_exception(
                    "function",
                    f"Error evaluating function at x={x_value}: {exc}",
                )

        return fn

    def __parse_tasks_from_file(self, path: str) -> list[dict]:
        """
        Parse a .txt file. Each non-empty, non-comment line:
            function<TAB>a<TAB>b<TAB>eps<TAB>h
        Returns a list of dicts: {expr, a, b, eps, h}.
        """
        tasks: list[dict] = []

        try:
            with open(path, "r", encoding="utf-8") as f:
                raw_lines = f.readlines()
        except OSError as exc:
            raise arguments_exception(
                "-f", f"Unable to read file {path}: {exc}"
            )

        for lineno, raw in enumerate(raw_lines, start=1):
            line = raw.strip()
            if not line or line.startswith("#"):
                continue

            parts = line.split("\t")
            if len(parts) != 5:
                raise arguments_exception(
                    "-f",
                    f"Line {lineno}: expected 5 tab-separated fields "
                    f"(function, a, b, eps, h), got {len(parts)}. "
                    f"Line: {line!r}",
                )

            expr, a_s, b_s, eps_s, h_s = (p.strip() for p in parts)

            if not expr:
                raise arguments_exception(
                    "-f", f"Line {lineno}: function expression is empty."
                )

            try:
                a = float(a_s)
                b = float(b_s)
                eps = float(eps_s)
                h = float(h_s)
            except ValueError as exc:
                raise arguments_exception(
                    "-f",
                    f"Line {lineno}: cannot parse numbers ({exc}). "
                    f"Line: {line!r}",
                )

            if a >= b:
                raise arguments_exception(
                    "-f", f"Line {lineno}: a must be strictly less than b."
                )
            if eps <= 0:
                raise arguments_exception(
                    "-f", f"Line {lineno}: eps must be positive."
                )
            if h <= 0:
                raise arguments_exception(
                    "-f", f"Line {lineno}: h must be positive."
                )

            tasks.append(
                {"expr": expr, "a": a, "b": b, "eps": eps, "h": h}
            )

        if not tasks:
            raise arguments_exception(
                "-f", f"File {path} contains no valid task lines."
            )

        return tasks

    def __solve_one(
        self, expr: str, a: float, b: float, eps: float, h: float
    ) -> dict:
        """Run the method for a single (function, segment, eps, h) tuple."""
        fn = self.__build_function_from_expression(expr)
        segment = Segment(a, b)
        method = bisection_method(fn)
        root, value, iterations, kind, warning = method.bisection_extrema(
            segment, eps, h
        )
        return {
            "expr": expr,
            "a": a,
            "b": b,
            "eps": eps,
            "h": h,
            "root": root,
            "value": value,
            "iterations": iterations,
            "kind": kind,
            "warning": warning,
        }

    def __write_results_to_file(self, path: str, results: list[dict]) -> None:
        """Write results to a tab-separated .txt file with a header."""
        header = (
            "# function\ta\tb\teps\th\troot\tvalue\tkind\titerations\twarning"
        )
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write(header + "\n")
                for r in results:
                    warning = r.get("warning") or "-"
                    line = "\t".join(
                        [
                            str(r["expr"]),
                            str(r["a"]),
                            str(r["b"]),
                            str(r["eps"]),
                            str(r["h"]),
                            str(r["root"]),
                            str(r["value"]),
                            str(r["kind"]),
                            str(r["iterations"]),
                            warning,
                        ]
                    )
                    f.write(line + "\n")
        except OSError as exc:
            raise arguments_exception(
                "-o", f"Unable to write results to file {path}: {exc}"
            )

    def run(self, argv: list[str] | None = None) -> int:
        try:
            args = self.__parser.parse_args(argv)

            if args.help:
                self.__print_help()
                return 0

            self.__validate_args(args)

            if args.file is not None:
                tasks = self.__parse_tasks_from_file(args.file)
            else:
                tasks = [
                    {
                        "expr": args.function,
                        "a": args.a,
                        "b": args.b,
                        "eps": args.eps if args.eps is not None else 1e-6,
                        "h": args.h if args.h is not None else 1e-5,
                    }
                ]

            total = len(tasks)
            failures = 0
            results: list[dict] = []

            for idx, task in enumerate(tasks, start=1):
                try:
                    result = self.__solve_one(
                        task["expr"],
                        task["a"],
                        task["b"],
                        task["eps"],
                        task["h"],
                    )
                    results.append(result)
                    self.__print_result(idx, total, result)
                except (arguments_exception, operation_exception) as exc:
                    failures += 1
                    print(f"--- Task {idx}/{total} (FAILED) ---", file=sys.stderr)
                    print(f"Function        : {task['expr']}", file=sys.stderr)
                    print(exc, file=sys.stderr)
                    print(file=sys.stderr)

            if args.output is not None and results:
                self.__write_results_to_file(args.output, results)
                print(f"Результаты записаны в файл: {args.output}")

            if failures:
                print(
                    f"Completed with {failures} failed task(s) out of {total}.",
                    file=sys.stderr,
                )
                return 3 if failures < total else 2
            return 0

        except arguments_exception as exc:
            print(exc, file=sys.stderr)
            print("\nUse -h for help.", file=sys.stderr)
            return 2
        except operation_exception as exc:
            print(exc, file=sys.stderr)
            return 3
        except Exception as exc:  # pragma: no cover
            print(f"Unexpected error: {exc}", file=sys.stderr)
            return 1

    def __print_result(self, index: int, total: int, r: dict) -> None:
        print(f"--- Функция {index}/{total} ---")
        print(f"Функция         : {r['expr']}")
        print(f"Отрезок         : [{r['a']}; {r['b']}]")
        print(f"eps / h         : {r['eps']} / {r['h']}")
        if r.get("warning") is not None:
            print(f"Предупреждение  : {r['warning']}")
        print(f"Точка экстремума: x = {r['root']}")
        print(f"Значение функции: f(x) = {r['value']}")
        print(f"Тип экстремума  : {r['kind']}")
        print(f"Кол-во итераций : {r['iterations']}")
        print()