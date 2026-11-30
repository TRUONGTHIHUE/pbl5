"""Phân tích và dự đoán sinh viên qua môn Toán bằng SVM-RBF.

Chạy:
    python svm_student_performance.py

Đầu vào mặc định: student-mat.csv đặt cùng thư mục với file này.
Kết quả được ghi vào thư mục outputs/.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from scipy.stats import chi2_contingency, pointbiserialr
from sklearn.compose import ColumnTransformer
from sklearn.metrics import (
    ConfusionMatrixDisplay,
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import GridSearchCV, StratifiedKFold, cross_val_predict
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import MinMaxScaler, OneHotEncoder
from sklearn.svm import SVC


RANDOM_STATE = 42
C_VALUES = [0.01, 0.1, 1, 10, 100]
GAMMA_VALUES = [0.001, 0.01, 0.1, 1]

FEATURE_GROUPS = {
    "Học tập": [
        "studytime", "failures", "schoolsup", "famsup", "paid", "higher",
        "internet", "absences",
    ],
    "Lối sống": ["freetime", "goout", "Dalc", "Walc", "health", "activities"],
    "Gia đình": ["Medu", "Fedu", "Mjob", "Fjob", "famsize", "Pstatus"],
    "Mối quan hệ": ["romantic", "famrel", "guardian"],
}

# Các biến yes/no hoặc định danh được one-hot encoding và dùng chi-square.
CATEGORICAL_FEATURES = {
    "schoolsup", "famsup", "paid", "higher", "internet", "activities",
    "Mjob", "Fjob", "famsize", "Pstatus", "romantic", "guardian",
}

# Các biến số đếm/thứ bậc được MinMax scaling và dùng point-biserial correlation.
NUMERIC_FEATURES = {
    "studytime", "failures", "absences", "freetime", "goout", "Dalc",
    "Walc", "health", "Medu", "Fedu", "famrel",
}

EXPECTED_COLUMNS = {
    "school", "sex", "age", "address", "famsize", "Pstatus", "Medu", "Fedu",
    "Mjob", "Fjob", "reason", "guardian", "traveltime", "studytime", "failures",
    "schoolsup", "famsup", "paid", "activities", "nursery", "higher", "internet",
    "romantic", "famrel", "freetime", "goout", "Dalc", "Walc", "health",
    "absences", "G1", "G2", "G3",
}


def load_data(path: Path) -> pd.DataFrame:
    """Đọc đúng file môn Toán và kiểm tra cấu trúc trước khi phân tích."""
    data = pd.read_csv(path, sep=";")
    missing_columns = EXPECTED_COLUMNS - set(data.columns)
    if missing_columns:
        raise ValueError(f"Thiếu cột bắt buộc: {sorted(missing_columns)}")
    if data.empty:
        raise ValueError("Dataset rỗng")
    if data.shape != (395, 33):
        raise ValueError(
            f"Dataset không đúng file student-mat.csv của UCI: "
            f"cần 395 dòng × 33 cột, nhận được {data.shape[0]} × {data.shape[1]}")
    if data[list(EXPECTED_COLUMNS)].isna().any().any():
        raise ValueError("Dataset có giá trị thiếu; cần xử lý trước khi huấn luyện")
    if data.duplicated().any():
        raise ValueError("Dataset student-mat.csv không được có dòng trùng")
    if not data["G3"].between(0, 20).all():
        raise ValueError("G3 phải nằm trong thang điểm 0–20")
    data = data.copy()
    data["label"] = (data["G3"] >= 10).astype(int)
    return data


def feature_role(feature: str) -> str:
    for group, features in FEATURE_GROUPS.items():
        if feature in features:
            return group
    if feature == "G3":
        return "Tạo nhãn"
    if feature in {"G1", "G2"}:
        return "Không dùng (điểm kỳ trước)"
    return "Không dùng"


def save_dataset_summary(data: pd.DataFrame, output_dir: Path) -> None:
    summary = pd.DataFrame({
        "feature": data.drop(columns="label").columns,
        "dtype": [str(dtype) for dtype in data.drop(columns="label").dtypes],
    })
    summary["vai_tro"] = summary["feature"].map(feature_role)
    summary.to_csv(output_dir / "dataset_features.csv", index=False, encoding="utf-8-sig")

    label_counts = data["label"].value_counts().sort_index()
    pd.DataFrame({
        "label": ["fail", "pass"],
        "so_luong": [int(label_counts.get(0, 0)), int(label_counts.get(1, 0))],
        "ty_le": [float(label_counts.get(0, 0) / len(data)),
                  float(label_counts.get(1, 0) / len(data))],
    }).to_csv(output_dir / "label_distribution.csv", index=False, encoding="utf-8-sig")

    fig, ax = plt.subplots(figsize=(6.5, 4.2))
    counts = [int(label_counts.get(0, 0)), int(label_counts.get(1, 0))]
    bars = ax.bar(["Fail (G3 < 10)", "Pass (G3 ≥ 10)"], counts,
                  color=["#d95f5f", "#4c9f70"])
    ax.set_title("Phân bố nhãn của 395 sinh viên môn Toán")
    ax.set_ylabel("Số sinh viên")
    for bar, value in zip(bars, counts):
        ax.text(bar.get_x() + bar.get_width() / 2, value + 4,
                f"{value}\n({value / len(data):.1%})", ha="center")
    ax.set_ylim(0, max(counts) * 1.18)
    fig.tight_layout()
    fig.savefig(output_dir / "label_distribution.png", dpi=180)
    plt.close(fig)


def association_analysis(data: pd.DataFrame, output_dir: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    chi_rows = []
    for feature in sorted(CATEGORICAL_FEATURES):
        table = pd.crosstab(data[feature], data["label"])
        chi2, p_value, dof, _ = chi2_contingency(table)
        pass_rates = data.groupby(feature, observed=True)["label"].mean()
        chi_rows.append({
            "feature": feature,
            "chi2": chi2,
            "df": dof,
            "p_value": p_value,
            "significant_0_05": p_value < 0.05,
            "min_pass_rate": pass_rates.min(),
            "max_pass_rate": pass_rates.max(),
        })
    chi_result = pd.DataFrame(chi_rows).sort_values("p_value").reset_index(drop=True)
    chi_result.to_csv(output_dir / "chi_square_results.csv", index=False,
                      encoding="utf-8-sig")

    numeric_rows = []
    for feature in sorted(NUMERIC_FEATURES):
        correlation, p_value = pointbiserialr(data["label"], data[feature])
        numeric_rows.append({
            "feature": feature,
            "point_biserial_r": correlation,
            "abs_r": abs(correlation),
            "p_value": p_value,
            "significant_0_05": p_value < 0.05,
            "mean_fail": data.loc[data["label"] == 0, feature].mean(),
            "mean_pass": data.loc[data["label"] == 1, feature].mean(),
        })
    numeric_result = pd.DataFrame(numeric_rows).sort_values(
        "abs_r", ascending=False).reset_index(drop=True)
    numeric_result.to_csv(output_dir / "numeric_association_results.csv", index=False,
                          encoding="utf-8-sig")

    _plot_categorical_pass_rates(data, output_dir)
    _plot_numeric_boxplots(data, output_dir)
    return chi_result, numeric_result


def _plot_categorical_pass_rates(data: pd.DataFrame, output_dir: Path) -> None:
    features = sorted(CATEGORICAL_FEATURES)
    fig, axes = plt.subplots(4, 3, figsize=(14, 15))
    for ax, feature in zip(axes.flat, features):
        rates = data.groupby(feature, observed=True)["label"].mean().sort_values()
        ax.bar([str(x) for x in rates.index], rates.values, color="#4c78a8")
        ax.set_title(feature)
        ax.set_ylim(0, 1)
        ax.set_ylabel("Tỷ lệ pass")
        ax.tick_params(axis="x", rotation=35)
    fig.suptitle("Tỷ lệ qua môn theo các đặc trưng categorical", fontsize=15, y=1.01)
    fig.tight_layout()
    fig.savefig(output_dir / "categorical_pass_rates.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def _plot_numeric_boxplots(data: pd.DataFrame, output_dir: Path) -> None:
    features = sorted(NUMERIC_FEATURES)
    plot_data = data.assign(Ket_qua=data["label"].map({0: "Fail", 1: "Pass"}))
    fig, axes = plt.subplots(4, 3, figsize=(14, 15))
    for ax, feature in zip(axes.flat, features):
        sns.boxplot(data=plot_data, x="Ket_qua", y=feature, ax=ax,
                    hue="Ket_qua", legend=False, palette=["#d95f5f", "#4c9f70"])
        ax.set_title(feature)
        ax.set_xlabel("")
    axes.flat[-1].axis("off")
    fig.suptitle("Phân bố đặc trưng numeric theo kết quả qua môn", fontsize=15, y=1.01)
    fig.tight_layout()
    fig.savefig(output_dir / "numeric_boxplots.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def make_pipeline(features: list[str]) -> Pipeline:
    categorical = [feature for feature in features if feature in CATEGORICAL_FEATURES]
    numeric = [feature for feature in features if feature in NUMERIC_FEATURES]
    if set(categorical + numeric) != set(features):
        raise ValueError(f"Chưa khai báo kiểu dữ liệu cho nhóm: {features}")
    preprocessor = ColumnTransformer(
        transformers=[
            ("categorical", OneHotEncoder(handle_unknown="ignore", sparse_output=False),
             categorical),
            ("numeric", MinMaxScaler(), numeric),
        ],
        remainder="drop",
    )
    return Pipeline([
        ("preprocess", preprocessor),
        ("svm", SVC(kernel="rbf")),
    ])


def svm_analysis(data: pd.DataFrame, output_dir: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    y = data["label"]
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)
    param_grid = {
        "svm__C": C_VALUES,
        "svm__gamma": GAMMA_VALUES,
    }
    scoring = {
        "accuracy": "accuracy",
        "precision": "precision",
        "recall": "recall",
        "f1": "f1",
    }
    summary_rows = []
    fold_rows = []
    all_grid_rows = []
    confusion_data = []

    for group_name, features in FEATURE_GROUPS.items():
        X = data[features]
        search = GridSearchCV(
            estimator=make_pipeline(features),
            param_grid=param_grid,
            scoring=scoring,
            refit="f1",
            cv=cv,
            n_jobs=-1,
            return_train_score=False,
        )
        search.fit(X, y)

        grid_frame = pd.DataFrame(search.cv_results_)
        for _, row in grid_frame.iterrows():
            all_grid_rows.append({
                "nhom": group_name,
                "C": row["param_svm__C"],
                "gamma": row["param_svm__gamma"],
                "mean_accuracy": row["mean_test_accuracy"],
                "std_accuracy": row["std_test_accuracy"],
                "mean_precision": row["mean_test_precision"],
                "std_precision": row["std_test_precision"],
                "mean_recall": row["mean_test_recall"],
                "std_recall": row["std_test_recall"],
                "mean_f1": row["mean_test_f1"],
                "std_f1": row["std_test_f1"],
                "rank_f1": int(row["rank_test_f1"]),
            })

        best = search.best_params_
        best_pipeline = make_pipeline(features).set_params(**best)
        predictions = cross_val_predict(best_pipeline, X, y, cv=cv, n_jobs=-1)
        cm = confusion_matrix(y, predictions, labels=[0, 1])
        confusion_data.append((group_name, cm))
        summary_rows.append({
            "nhom": group_name,
            "so_feature_goc": len(features),
            "C_tot_nhat": best["svm__C"],
            "gamma_tot_nhat": best["svm__gamma"],
            "accuracy_oof": accuracy_score(y, predictions),
            "precision_oof": precision_score(y, predictions, zero_division=0),
            "recall_oof": recall_score(y, predictions, zero_division=0),
            "f1_oof": f1_score(y, predictions, zero_division=0),
            "tn": int(cm[0, 0]),
            "fp": int(cm[0, 1]),
            "fn": int(cm[1, 0]),
            "tp": int(cm[1, 1]),
        })

        for fold_index, (train_index, valid_index) in enumerate(cv.split(X, y), start=1):
            model = make_pipeline(features).set_params(**best)
            model.fit(X.iloc[train_index], y.iloc[train_index])
            fold_prediction = model.predict(X.iloc[valid_index])
            fold_y = y.iloc[valid_index]
            fold_rows.append({
                "nhom": group_name,
                "fold": fold_index,
                "train_size": len(train_index),
                "validation_size": len(valid_index),
                "validation_fail": int((fold_y == 0).sum()),
                "validation_pass": int((fold_y == 1).sum()),
                "accuracy": accuracy_score(fold_y, fold_prediction),
                "precision": precision_score(fold_y, fold_prediction, zero_division=0),
                "recall": recall_score(fold_y, fold_prediction, zero_division=0),
                "f1": f1_score(fold_y, fold_prediction, zero_division=0),
            })

    summary = pd.DataFrame(summary_rows).sort_values("f1_oof", ascending=False)
    folds = pd.DataFrame(fold_rows)
    all_grid = pd.DataFrame(all_grid_rows)
    summary.to_csv(output_dir / "svm_group_summary.csv", index=False, encoding="utf-8-sig")
    folds.to_csv(output_dir / "svm_fold_metrics.csv", index=False, encoding="utf-8-sig")
    all_grid.to_csv(output_dir / "svm_grid_all_results.csv", index=False,
                    encoding="utf-8-sig")
    _plot_model_comparison(summary, output_dir)
    _plot_confusion_matrices(confusion_data, output_dir)
    return summary, folds


def _plot_model_comparison(summary: pd.DataFrame, output_dir: Path) -> None:
    metrics = ["accuracy_oof", "precision_oof", "recall_oof", "f1_oof"]
    labels = ["Accuracy", "Precision", "Recall", "F1-score"]
    x = np.arange(len(summary))
    width = 0.19
    fig, ax = plt.subplots(figsize=(11, 5.8))
    for index, (metric, label) in enumerate(zip(metrics, labels)):
        ax.bar(x + (index - 1.5) * width, summary[metric], width, label=label)
    ax.set_xticks(x, summary["nhom"])
    ax.set_ylim(0, 1)
    ax.set_ylabel("Giá trị")
    ax.set_title("So sánh SVM-RBF theo bốn nhóm đặc trưng (dự đoán OOF)")
    ax.legend(ncol=4, loc="lower center", bbox_to_anchor=(0.5, -0.24))
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(output_dir / "svm_group_comparison.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def _plot_confusion_matrices(confusion_data, output_dir: Path) -> None:
    fig, axes = plt.subplots(2, 2, figsize=(10, 8.5))
    for ax, (group_name, matrix) in zip(axes.flat, confusion_data):
        ConfusionMatrixDisplay(matrix, display_labels=["Fail", "Pass"]).plot(
            ax=ax, colorbar=False, cmap="Blues")
        ax.set_title(group_name)
    fig.suptitle("Ma trận nhầm lẫn OOF của bốn nhóm đặc trưng", fontsize=15)
    fig.tight_layout()
    fig.savefig(output_dir / "confusion_matrices.png", dpi=180)
    plt.close(fig)


def save_run_metadata(data: pd.DataFrame, data_path: Path, output_dir: Path) -> None:
    metadata = {
        "rows": len(data),
        "original_columns": len(data.columns) - 1,
        "missing_values": int(data.drop(columns="label").isna().sum().sum()),
        "duplicate_rows": int(data.drop(columns="label").duplicated().sum()),
        "pass_count": int(data["label"].sum()),
        "fail_count": int((data["label"] == 0).sum()),
        "label_rule": "pass nếu G3 >= 10; fail nếu G3 < 10",
        "cv": "StratifiedKFold(n_splits=5, shuffle=True, random_state=42)",
        "selection_metric": "mean validation F1-score",
        "C_values": C_VALUES,
        "gamma_values": GAMMA_VALUES,
        "dataset_file": data_path.name,
        "dataset_sha256": hashlib.sha256(data_path.read_bytes()).hexdigest(),
        "dataset_source": "UCI Student Performance, ID 320, môn Toán",
    }
    (output_dir / "run_metadata.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path,
                        default=Path(__file__).resolve().parent / "student-mat.csv")
    parser.add_argument("--output", type=Path,
                        default=Path(__file__).resolve().parent / "outputs")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)

    sns.set_theme(style="whitegrid", font_scale=0.92)
    data = load_data(args.data)
    save_dataset_summary(data, args.output)
    chi_result, numeric_result = association_analysis(data, args.output)
    model_summary, _ = svm_analysis(data, args.output)
    save_run_metadata(data, args.data, args.output)

    print(f"Dataset: {len(data)} mẫu; pass={int(data.label.sum())}; "
          f"fail={int((data.label == 0).sum())}")
    print("\nChi-square (xếp theo p-value):")
    print(chi_result[["feature", "chi2", "p_value", "significant_0_05"]].to_string(index=False))
    print("\nNumeric association (xếp theo |r|):")
    print(numeric_result[["feature", "point_biserial_r", "p_value",
                          "significant_0_05"]].to_string(index=False))
    print("\nSVM-RBF theo nhóm:")
    print(model_summary.to_string(index=False))
    print(f"\nĐã ghi kết quả vào: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
