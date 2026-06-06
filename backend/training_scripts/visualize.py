import pickle
from pathlib import Path
from typing import Any, cast

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from matplotlib.backends.backend_pdf import PdfPages
from sklearn.manifold import TSNE  # type: ignore[reportMissingImports]
from sklearn.metrics import (
    auc,
    average_precision_score,
    classification_report,
    confusion_matrix,
    precision_recall_curve,
    roc_curve,
)
from sklearn.preprocessing import label_binarize
from tensorflow.keras import layers, models  # type: ignore[reportMissingImports]
from tensorflow.keras.applications.efficientnet import preprocess_input  # type: ignore[reportMissingImports]
from tensorflow.keras.preprocessing.image import ImageDataGenerator  # type: ignore[reportMissingImports]

from config import IMG_SHAPE, LOGS_DIR, TEST_DIR, VAL_DIR
from model_builder import ModelBuilder
from report_labels import EvaluationLabelFormatter
from run_artifacts import RunArtifacts, resolve_run_artifacts
from training_hparams import TrainingHyperparams


_REPORT_TABLE_COL_WIDTHS = [0.42, 0.14, 0.14, 0.14, 0.12]


def _apply_report_table_layout(
    table,
    *,
    row_count: int,
    class_column_index: int = 0,
) -> None:
    """Left-align class names so short labels do not overlap metric columns."""
    for row_index in range(1, row_count):
        cell = table[(row_index, class_column_index)]
        cell._loc = "left"
        cell.PAD = 0.04


def get_unique_path(base_path: Path) -> Path:
    if not base_path.exists():
        return base_path
    counter = 1
    while True:
        candidate = base_path.parent / f"{base_path.stem}({counter}){base_path.suffix}"
        if not candidate.exists():
            return candidate
        counter += 1


def plot_learning_curves(pdf, history_path: Path) -> None:
    if not history_path.exists():
        print(f"(!) Warning: History file not found at {history_path}. Skipping Learning Curves.")
        return

    with open(history_path, "rb") as f:
        history = pickle.load(f)

    plt.figure(figsize=(12, 5))

    plt.subplot(1, 2, 1)
    plt.plot(history.get("accuracy", []), label="Train Acc", linewidth=2)
    plt.plot(history.get("val_accuracy", []), label="Val Acc", linewidth=2, linestyle="--")
    plt.title("Learning Curve: Accuracy")
    plt.xlabel("Epochs")
    plt.ylabel("Accuracy")
    plt.legend(loc="lower right")
    plt.grid(True, alpha=0.3)

    plt.subplot(1, 2, 2)
    plt.plot(history.get("loss", []), label="Train Loss", linewidth=2)
    plt.plot(history.get("val_loss", []), label="Val Loss", linewidth=2, linestyle="--")
    plt.title("Learning Curve: Loss")
    plt.xlabel("Epochs")
    plt.ylabel("Loss")
    plt.legend(loc="upper right")
    plt.grid(True, alpha=0.3)

    plt.tight_layout()
    pdf.savefig()
    plt.close()


def plot_multiclass_roc(pdf, y_true, y_pred_probs, display_labels: list[str]) -> None:
    n_classes = len(display_labels)
    y_true_bin = label_binarize(y_true, classes=range(n_classes))
    plt.figure(figsize=(11, 8))
    for i in range(n_classes):
        fpr, tpr, _ = roc_curve(y_true_bin[:, i], y_pred_probs[:, i])
        roc_auc = auc(fpr, tpr)
        plt.plot(fpr, tpr, lw=2, label=f"{display_labels[i]} (AUC = {roc_auc:.2f})")
    plt.plot([0, 1], [0, 1], "k--", lw=2, alpha=0.5)
    plt.xlim([0.0, 1.0])
    plt.ylim([0.0, 1.05])
    plt.xlabel("False Positive Rate")
    plt.ylabel("True Positive Rate")
    plt.title("ROC Curve")
    plt.legend(loc="center left", bbox_to_anchor=(1.02, 0.5), fontsize=8)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    pdf.savefig()
    plt.close()


def plot_precision_recall_curve(pdf, y_true, y_pred_probs, display_labels: list[str]) -> None:
    n_classes = len(display_labels)
    y_true_bin = label_binarize(y_true, classes=range(n_classes))
    plt.figure(figsize=(11, 8))
    for i in range(n_classes):
        precision, recall, _ = precision_recall_curve(y_true_bin[:, i], y_pred_probs[:, i])
        avg_prec = average_precision_score(y_true_bin[:, i], y_pred_probs[:, i])
        plt.plot(recall, precision, lw=2, label=f"{display_labels[i]} (AP = {avg_prec:.2f})")
    plt.xlabel("Recall")
    plt.ylabel("Precision")
    plt.title("Precision-Recall Curve")
    plt.legend(loc="center left", bbox_to_anchor=(1.02, 0.5), fontsize=8)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    pdf.savefig()
    plt.close()


def plot_classification_summary_table(
    pdf,
    report: dict[str, Any],
    *,
    split_name: str,
    weights_file: str,
) -> None:
    acc = cast(float, report["accuracy"])
    macro = cast(dict[str, float], report["macro avg"])
    weighted = cast(dict[str, float], report["weighted avg"])

    summary_data = [
        ["Metric", "Precision", "Recall", "F1-Score", "Support"],
        ["Total Accuracy", "-", "-", f"{acc:.4f}", f"{macro['support']}"],
        [
            "Macro Avg",
            f"{macro['precision']:.4f}",
            f"{macro['recall']:.4f}",
            f"{macro['f1-score']:.4f}",
            f"{macro['support']}",
        ],
        [
            "Weighted Avg",
            f"{weighted['precision']:.4f}",
            f"{weighted['recall']:.4f}",
            f"{weighted['f1-score']:.4f}",
            f"{weighted['support']}",
        ],
    ]

    plt.figure(figsize=(10, 4))
    plt.axis("tight")
    plt.axis("off")
    plt.title(
        f"{split_name} Performance Summary: {weights_file}",
        fontsize=14,
        weight="bold",
        pad=20,
    )
    table = plt.table(
        cellText=summary_data,
        loc="center",
        cellLoc="center",
        colWidths=_REPORT_TABLE_COL_WIDTHS,
    )
    table.auto_set_font_size(False)
    table.set_fontsize(11)
    table.scale(1, 2)
    _apply_report_table_layout(table, row_count=len(summary_data))
    plt.tight_layout()
    pdf.savefig()
    plt.close()


def plot_per_class_classification_report(
    pdf,
    report: dict[str, Any],
    class_names: list[str],
    display_labels: list[str],
    *,
    split_name: str,
    weights_file: str,
) -> None:
    rows = [["Class", "Precision", "Recall", "F1-Score", "Support"]]
    for directory_name, display_label in zip(class_names, display_labels, strict=True):
        metrics = cast(dict[str, float], report[directory_name])
        rows.append(
            [
                display_label,
                f"{metrics['precision']:.4f}",
                f"{metrics['recall']:.4f}",
                f"{metrics['f1-score']:.4f}",
                f"{int(metrics['support'])}",
            ]
        )

    fig_height = max(6.5, 0.5 * len(rows) + 2.0)
    plt.figure(figsize=(14, fig_height))
    plt.axis("tight")
    plt.axis("off")
    plt.title(
        f"{split_name} Per-Class Classification Report: {weights_file}",
        fontsize=14,
        weight="bold",
        pad=20,
    )
    plt.figtext(
        0.5,
        0.01,
        "Short labels for layout; full folder keys unchanged in training weights.",
        ha="center",
        fontsize=8,
        color="0.35",
    )
    table = plt.table(
        cellText=rows,
        loc="center",
        cellLoc="center",
        colWidths=_REPORT_TABLE_COL_WIDTHS,
    )
    table.auto_set_font_size(False)
    table.set_fontsize(10)
    table.scale(1, 1.9)
    _apply_report_table_layout(table, row_count=len(rows))
    plt.subplots_adjust(bottom=0.06)
    pdf.savefig()
    plt.close()


def plot_confusion_matrix_counts(
    pdf,
    y_true,
    y_pred,
    display_labels: list[str],
    *,
    split_name: str,
    weights_file: str,
) -> None:
    cm = confusion_matrix(y_true, y_pred)
    label_count = len(display_labels)
    fig_size = max(10.0, 0.55 * label_count + 4.0)
    plt.figure(figsize=(fig_size, fig_size - 1.0))
    sns.heatmap(
        cm,
        annot=True,
        fmt="d",
        cmap="Blues",
        xticklabels=display_labels,
        yticklabels=display_labels,
    )
    plt.title(f"{split_name} Confusion Matrix (Counts) - {weights_file}")
    plt.ylabel("True Label")
    plt.xlabel("Predicted Label")
    plt.xticks(rotation=40, ha="right", fontsize=8)
    plt.yticks(rotation=0, fontsize=8)
    plt.tight_layout()
    pdf.savefig()
    plt.close()


def plot_confusion_matrix_normalized(
    pdf,
    y_true,
    y_pred,
    display_labels: list[str],
    *,
    split_name: str,
    weights_file: str,
) -> None:
    """Row-normalized confusion matrix (each true class row sums to 100%)."""
    cm = confusion_matrix(y_true, y_pred).astype(float)
    row_sums = cm.sum(axis=1, keepdims=True)
    cm_norm = np.divide(cm, row_sums, out=np.zeros_like(cm), where=row_sums != 0)
    mean_recall = float(np.mean(np.diag(cm_norm)))

    label_count = len(display_labels)
    fig_size = max(10.0, 0.55 * label_count + 4.0)
    plt.figure(figsize=(fig_size, fig_size - 1.0))
    sns.heatmap(
        cm_norm,
        annot=True,
        fmt=".1%",
        cmap="Blues",
        vmin=0.0,
        vmax=1.0,
        xticklabels=display_labels,
        yticklabels=display_labels,
    )
    plt.title(
        f"{split_name} Confusion Matrix (Normalized by True Class) - {weights_file}\n"
        f"Mean recall (diagonal): {mean_recall:.1%}",
        fontsize=12,
        weight="bold",
    )
    plt.ylabel("True Label")
    plt.xlabel("Predicted Label")
    plt.xticks(rotation=40, ha="right", fontsize=8)
    plt.yticks(rotation=0, fontsize=8)
    plt.tight_layout()
    pdf.savefig()
    plt.close()


def create_eval_generator(data_dir: Path, batch_size: int, class_names: list[str] | None = None):
    generator_kwargs: dict[str, Any] = {
        "directory": data_dir,
        "target_size": IMG_SHAPE[:2],
        "batch_size": batch_size,
        "class_mode": "categorical",
        "shuffle": False,
    }
    if class_names is not None:
        generator_kwargs["classes"] = class_names

    return ImageDataGenerator(preprocessing_function=preprocess_input).flow_from_directory(
        **generator_kwargs
    )


def evaluate_generator(model, generator, class_names: list[str], split_name: str):
    print(f"Running {split_name.lower()} predictions...")
    generator.reset()
    y_true = generator.classes
    y_pred_probs = model.predict(generator, verbose=1)
    y_pred = np.argmax(y_pred_probs, axis=1)
    report = cast(
        dict[str, Any],
        classification_report(
            y_true,
            y_pred,
            target_names=class_names,
            output_dict=True,
            zero_division="warn",
        ),
    )
    return y_true, y_pred_probs, y_pred, report


def add_classification_pages(
    pdf,
    report: dict[str, Any],
    y_true,
    y_pred,
    class_names: list[str],
    display_labels: list[str],
    *,
    split_name: str,
    weights_file: str,
) -> None:
    plot_classification_summary_table(
        pdf, report, split_name=split_name, weights_file=weights_file
    )
    plot_per_class_classification_report(
        pdf,
        report,
        class_names,
        display_labels,
        split_name=split_name,
        weights_file=weights_file,
    )
    plot_confusion_matrix_counts(
        pdf,
        y_true,
        y_pred,
        display_labels,
        split_name=split_name,
        weights_file=weights_file,
    )
    plot_confusion_matrix_normalized(
        pdf,
        y_true,
        y_pred,
        display_labels,
        split_name=split_name,
        weights_file=weights_file,
    )


def plot_tsne_scatterplot(pdf, model, val_gen, display_labels: list[str]) -> None:
    print("Generating t-SNE Scatter Plot (This might take a moment)...")
    try:
        feature_extractor = models.Model(
            inputs=model.input,
            outputs=model.get_layer(ModelBuilder.FEATURE_LAYER_NAME).output,
        )
    except ValueError:
        print("Feature layer not found; falling back to shape-based lookup...")
        target_layer = None
        dense_units = TrainingHyperparams.load_for_training().dense_units
        for layer in model.layers:
            if isinstance(layer, layers.Dense) and layer.output_shape[-1] == dense_units:
                target_layer = layer
                break
        if target_layer is None:
            print("Error: Could not extract features for t-SNE. Skipping.")
            return
        feature_extractor = models.Model(inputs=model.input, outputs=target_layer.output)

    val_gen.reset()
    features = feature_extractor.predict(val_gen, verbose=1)
    tsne = TSNE(n_components=2, random_state=42, perplexity=30, max_iter=1000)
    tsne_results = tsne.fit_transform(features)

    df = pd.DataFrame(
        {
            "x": tsne_results[:, 0],
            "y": tsne_results[:, 1],
            "Disease": [display_labels[i] for i in val_gen.classes],
        }
    )

    plt.figure(figsize=(12, 10))
    sns.scatterplot(
        x="x",
        y="y",
        hue="Disease",
        palette=sns.color_palette("bright", len(display_labels)),
        data=df,
        legend="full",
        s=70,
        alpha=0.7,
    )
    plt.title("t-SNE Scatter Plot: Disease Class Clusters", fontsize=16)
    plt.xlabel("t-SNE Component 1")
    plt.ylabel("t-SNE Component 2")
    plt.legend(bbox_to_anchor=(1.02, 1), loc=2, borderaxespad=0.0, fontsize=8)
    plt.grid(True, alpha=0.1)
    plt.tight_layout()
    pdf.savefig()
    plt.close()


def main(artifacts: RunArtifacts | None = None) -> bool:
    run = artifacts or resolve_run_artifacts()
    weights_path = run.weights_path
    weights_file = run.weights_file
    history_path = run.history_path

    if not weights_path.exists():
        print(f"ERROR: Weights file not found at: {weights_path}")
        return False
    if not VAL_DIR.exists():
        print(f"Error: Validation directory not found at {VAL_DIR}")
        return False
    if not TEST_DIR.exists():
        print(f"(!) Warning: Test directory not found at {TEST_DIR}. Skipping test-set pages.")

    print(f"--- EVALUATING MODEL: {weights_file} (run {run.run_id}) ---")

    hp = TrainingHyperparams.load_for_training()
    eval_batch_size = hp.batch_size

    val_gen = create_eval_generator(VAL_DIR, eval_batch_size)
    class_names = list(val_gen.class_indices.keys())
    display_labels = EvaluationLabelFormatter.labels_for(class_names)

    print("Reconstructing model & loading weights...")
    try:
        model = ModelBuilder.create_model(
            hp.best_lr,
            trainable=False,
            dropout_after_gap=hp.dropout_after_gap,
            dropout_before_softmax=hp.dropout_before_softmax,
            dense_units=hp.dense_units,
            l2_reg=hp.l2_reg,
            label_smoothing=hp.label_smoothing,
            unfreeze_top_n=hp.unfreeze_top_n,
        )
        model.load_weights(str(weights_path))
        print("Weights loaded successfully.")
    except Exception as exc:
        print(f"Error loading model: {exc}")
        return False

    val_y_true, val_y_pred_probs, val_y_pred, val_report = evaluate_generator(
        model, val_gen, class_names, "Validation"
    )
    test_results = None
    if TEST_DIR.exists():
        test_gen = create_eval_generator(TEST_DIR, eval_batch_size, class_names)
        test_results = evaluate_generator(model, test_gen, class_names, "Test")

    report_name = "Evaluation_Report_b0.pdf"
    LOGS_DIR.mkdir(exist_ok=True, parents=True)
    base_pdf_path = LOGS_DIR / report_name
    final_pdf_path = get_unique_path(base_pdf_path)
    print(f"Generating PDF Report at: {final_pdf_path}")

    with PdfPages(final_pdf_path) as pdf:
        add_classification_pages(
            pdf,
            val_report,
            val_y_true,
            val_y_pred,
            class_names,
            display_labels,
            split_name="Validation",
            weights_file=weights_file,
        )
        if test_results is not None:
            test_y_true, _, test_y_pred, test_report = test_results
            add_classification_pages(
                pdf,
                test_report,
                test_y_true,
                test_y_pred,
                class_names,
                display_labels,
                split_name="Test",
                weights_file=weights_file,
            )
        plot_multiclass_roc(pdf, val_y_true, val_y_pred_probs, display_labels)
        plot_precision_recall_curve(pdf, val_y_true, val_y_pred_probs, display_labels)
        plot_tsne_scatterplot(pdf, model, val_gen, display_labels)
        plot_learning_curves(pdf, history_path)

    print(f"\nReport saved: {final_pdf_path}")
    return True


if __name__ == "__main__":
    raise SystemExit(0 if main() else 1)

