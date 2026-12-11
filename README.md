# Velodyne VLP-16 Mirror Reflection Dataset & Pipeline

Репозиторий содержит экспериментальные данные и конвейер обработки для исследования качества прямых и зеркально-отражённых измерений LiDAR Velodyne VLP-16 на оптической трассе 2.0 м.

## Структура проекта
- `1_raw_dataset/` — исходные (сырые) облака точек VLP-16 (`x, y, z, intensity, ring`) по 100 кадров на каждый режим и мишень.
- `2_processing_code/` — скрипты фильтрации ROI, сегментации плоскости методом RANSAC + SVD (`process_lidar.py`) и визуализации (`plot_results.py`).
- `3_processed_dataset/` — итоговый очищенный датасет: сегментированные облака мишеней (`segmented_clouds/`), покадровая таблица (`all_frames_metrics.csv`), сводная таблица (`final_summary_table.csv`) и графики (`analysis_plots.png`).

## Запуск
1. `cd 2_processing_code`
2. `python process_lidar.py`
3. `python plot_results.py`