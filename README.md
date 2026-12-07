<h1 align="center">TOPCollege — Algorithms</h1>
<p align="center"><b>Основы алгоритмизации и структуры данных</b></p>
<p align="center">TOP Academy · 2026</p>
<p align="center">
</p>

##  О репозитории

Домашние, практические и лабораторные работы по дисциплине «Основы алгоритмизации». Материалы распределены по темам учебного курса.

##  Содержание

| № | Тема | Материалы |
|:---:|---|---|
| 01 | [Основы алгоритмизации](./01-algorithm-basics/) | Исходные материалы |
| 02 | [Критерии эффективности алгоритмов](./02-efficiency/) | Исходные материалы |
| 03 | [Асимптотическая сложность Big-O](./03-big-o/) | Исходные материалы |
| 04 | [Списки, массивы и неупорядоченный поиск](./04-unsorted-search/) | Исходные материалы |
| 05 | [Поиск в упорядоченном массиве](./05-sorted-search/) | Исходные материалы |
| 06 | [Хеширование](./06-hashing/) | Исходные материалы |
| 07 | [Записи, множества и строки](./07-records-sets-strings/) | Исходные материалы |
| 08 | [Основы графов](./08-graphs/) | Исходные материалы |
| 09 | [Представление графов в памяти](./09-graph-representation/) | Исходные материалы |
| 10 | [Обход графов и кратчайшие пути](./10-graph-algorithms/) | Исходные материалы |
| 11 | [Файлы и внешняя сортировка](./11-files-external-sort/) | Расчёты и программное решение |

Дополнительные материалы: [архив нераспределённых работ](./unclassified-originals/).

##  Файлы и внешняя сортировка

В разделе 11 представлены восемь задач по прямому доступу, индексам, слиянию, внешней сортировке и замещающему отбору.

| Файл | Назначение |
|---|---|
| [calculations.md](./11-files-external-sort/Практика/calculations.md) | Расчётная часть |
| [solve.py](./11-files-external-sort/Практика/solve.py) | Программная часть |
| [results.json](./11-files-external-sort/Практика/results.json) | Результаты экспериментов |
| [transfers.png](./11-files-external-sort/Практика/transfers.png) | Диаграмма передач |

<details>
<summary>Диаграмма эксперимента</summary>

![Диаграмма передач](./11-files-external-sort/Практика/transfers.png)

</details>

##  Запуск

```bash
git clone https://github.com/fLORIN-org/TOPCollege-Algorithms.git
cd TOPCollege-Algorithms
python -m pip install matplotlib
cd "11-files-external-sort/Практика"
python solve.py
```

## Автор

[FloRiN](https://github.com/fLORIN-org) · TOP Academy

---

<p align="center">Algorithms & Data Structures · 2026</p>
