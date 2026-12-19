import json
from pathlib import Path
import hashlib
import math

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# HepatoGuard — recorded model development and held-out test evaluation.
# All summary metrics below are transcribed from the project notebook.
# ROC/PR points must be exported from the actual held-out scores.

BLUE = "#2563EB"
NAVY = "#172554"
CYAN = "#0891B2"
TEAL = "#0F766E"
AMBER = "#D97706"
SLATE = "#64748B"
LIGHT = "#E8F0FF"
MODELS = ["Logistic Regression", "Decision Tree", "Random Forest", "XGBoost"]
SHORT = ["Logistic Regression", "Decision Tree", "Random Forest", "XGBoost"]
COLORS = [BLUE, SLATE, TEAL, AMBER]
ROOT = Path(__file__).resolve().parents[1]

st.html("""
<style>
[data-testid="stMainBlockContainer"] {
  padding-top:3.8rem!important;padding-left:2.5rem!important;padding-right:2.5rem!important;padding-bottom:1rem!important;
}
.mp-title{font-size:34px;font-weight:750;color:#172554;margin:0}
.mp-subtitle{font-size:15px;color:#475569;margin:4px 0 12px}
.mp-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px;margin:8px 0 12px}
.mp-kpi{background:white;border:1px solid #DBE5F5;border-top:3px solid #2563EB;
      border-radius:14px;padding:16px 18px}
.mp-kpi-value{font-size:29px;font-weight:750;color:#2563EB;line-height:1.3}
.mp-kpi-label{font-size:15px;font-weight:650;color:#172554;margin-top:5px}
.mp-kpi-note{font-size:12px;color:#64748B;margin-top:3px}
.mp-note{background:#E8F0FF;border-left:3px solid #2563EB;border-radius:7px;padding:11px 14px;
      font-size:14px;color:#172554;line-height:1.5;margin:8px 0}
.mp-amber{background:#FFF7ED;border-left-color:#D97706}
.mp-section{font-size:22px;font-weight:750;color:#172554;margin-top:2px;margin-bottom:3px}
[data-testid="stTabs"] [role="tab"] {font-size:15px;font-weight:650;white-space:nowrap}
[class*="st-key-mp_card_"] {background:#FFFFFF;border-radius:14px;padding:12px}
@media(max-width:800px){.mp-grid{grid-template-columns:repeat(2,minmax(0,1fr))}
[data-testid="stMainBlockContainer"]{padding-left:1rem!important;padding-right:1rem!important}}
</style>
<div class="mp-title">Model Performance</div>
<div class="mp-subtitle">Evaluation of the finalized screening model and the experiments behind its selection.</div>
""")


def kpis(items):
    content = "".join(
        f'<div class="mp-kpi"><div class="mp-kpi-value">{value}</div>'
        f'<div class="mp-kpi-label">{label}</div><div class="mp-kpi-note">{note}</div></div>'
        for value, label, note in items
    )
    st.html(f'<div class="mp-grid">{content}</div>')


def note(message, warning=False):
    st.html(f'<div class="mp-note{" mp-amber" if warning else ""}">{message}</div>')


def heading(text):
    st.html(f'<div class="mp-section">{text}</div>')


def chart(fig, key, height=340):
    fig.update_layout(
        height=height, margin=dict(l=12, r=16, t=35, b=12),
        paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF",
        font=dict(family="Arial, sans-serif", size=13, color=NAVY),
        hoverlabel=dict(bgcolor="white", font_color=NAVY),
        legend=dict(orientation="h", y=1.13, x=0, font=dict(size=12)),
    )
    fig.update_xaxes(gridcolor="#E2E8F0", zerolinecolor="#CBD5E1", automargin=True)
    fig.update_yaxes(gridcolor="#E2E8F0", zerolinecolor="#CBD5E1", automargin=True)
    st.plotly_chart(
        fig, width="stretch", key=key,
        config={"displaylogo": False, "responsive": True, "modeBarButtonsToRemove": ["lasso2d", "select2d"]}
    )


def frame(df, decimals=4):
    st.dataframe(df.round(decimals), hide_index=True, width="stretch")


def metrics(tn, fp, fn, tp):
    return {
        "Accuracy": (tn + tp)/(tn + fp + fn + tp),
        "Precision": tp/(tp + fp),
        "Recall": tp/(tp + fn),
        "Specificity": tn/(tn + fp),
        "F1": 2*tp/(2*tp + fp + fn),
        "F2": 5*tp/(5*tp + fp + 4*fn),
    }


TN, FP, FN, TP = 667, 212, 35, 84
test = metrics(TN, FP, FN, TP)
rf = metrics(655, 224, 37, 82)

# Mean 5-fold stratified CV results, original 25 features, selected strategy.
baseline = pd.DataFrame([
    ["Logistic Regression", "With weights", .7425, .2753, .7060, .3958, .7909, .4243],
    ["Decision Tree", "Without weights", .8260, .2873, .3089, .2974, .6025, .1716],
    ["Random Forest", "Without weights", .8879, .6679, .1239, .2086, .7777, .4121],
    ["XGBoost", "With weights", .8716, .4461, .2878, .3489, .7605, .3757],
], columns=["Model", "Strategy", "Accuracy", "Precision", "Recall", "F1", "ROC-AUC", "AP"])

tuned = pd.DataFrame([
    ["Logistic Regression", .8190, .3451, .5736, .4307, .7943, .4285],
    ["Decision Tree", .8792, .4853, .1702, .2510, .7230, .3042],
    ["Random Forest", .8872, .7108, .0924, .1622, .7951, .4276],
    ["XGBoost", .8874, .5894, .1954, .2922, .7963, .4257],
], columns=["Model", "Accuracy", "Precision", "Recall", "F1", "ROC-AUC", "AP"])

weights = pd.DataFrame([
    ["Logistic Regression","Without weights",.8882,.6199,.1659,.2613,.9861,.7910,.4232],
    ["Logistic Regression","With weights",.7425,.2753,.7060,.3958,.7475,.7909,.4243],
    ["Decision Tree","Without weights",.8260,.2873,.3089,.2974,.8961,.6025,.1716],
    ["Decision Tree","With weights",.8172,.2315,.2310,.2310,.8967,.5638,.1476],
    ["Random Forest","Without weights",.8879,.6679,.1239,.2086,.9915,.7777,.4121],
    ["Random Forest","With weights",.8829,.6089,.0546,.0996,.9952,.7806,.3717],
    ["XGBoost","Without weights",.8802,.4926,.2080,.2919,.9712,.7627,.3700],
    ["XGBoost","With weights",.8716,.4461,.2878,.3489,.9508,.7605,.3757],
], columns=["Model","Strategy","Accuracy","Precision","Recall","F1","Specificity","ROC-AUC","AP"])

# Pooled out-of-fold classifications on training partition (3,989 records).
thresholds = pd.DataFrame([
    ["Logistic Regression","Default",.5000, .8190,.3447,.5735,.4306,.5063,.8523,273,519,203],
    ["Logistic Regression","Optimized",.3864,.7245,.2646,.7353,.3891,.5423,.7230,350,973,126],
    ["Decision Tree","Default",.5000,.8792,.4821,.1702,.2516,.1955,.9752,81,87,395],
    ["Decision Tree","Optimized",.0455,.6072,.1985,.7542,.3142,.4834,.5872,359,1450,117],
    ["Random Forest","Default",.5000,.8872,.7097,.0924,.1636,.1119,.9949,44,18,432],
    ["Random Forest","Optimized",.1268,.7343,.2743,.7458,.4011,.5550,.7327,355,939,121],
    ["XGBoost","Default",.5000,.8874,.5849,.1954,.2929,.2254,.9812,93,66,383],
    ["XGBoost","Optimized",.0832,.6801,.2423,.7899,.3708,.5440,.6652,376,1176,100],
], columns=["Model","Threshold strategy","Threshold","Accuracy","Precision","Recall","F1","F2","Specificity","TP","FP","FN"])

importance = pd.DataFrame([
    ["BMI",.0258,.1640,.0905,.1023,.0957],
    ["GGT",.0118,.0926,.0244,.0685,.0493],
    ["Waist circumference",.0474,.0283,.0843,.0297,.0474],
    ["AST",.0143,.0393,.0389,.0733,.0414],
    ["Glucose",.0150,.0093,.0097,.0549,.0222],
    ["Platelets",.0047,.0234,.0127,.0321,.0182],
    ["Total cholesterol",.0131,.0182,-.0024,.0330,.0155],
    ["HDL cholesterol",.0274,.0094,.0145,-.0013,.0125],
    ["Hemoglobin",.0027,.0048,.0043,.0246,.0091],
    ["Creatinine",.0110,.0065,.0043,.0131,.0087],
    ["Bilirubin",-.0071,.0181,.0113,.0054,.0069],
    ["Age",.0022,.0109,.0022,.0073,.0056],
    ["White blood cells",.0127,.0042,-.0057,.0112,.0056],
    ["Albumin",.0065,.0053,.0022,.0072,.0053],
    ["Triglycerides",.0049,-.0007,.0014,.0142,.0050],
    ["ALP",.0083,-.0021,.0062,.0048,.0043],
    ["ALT",.0018,.0142,-.0022,.0003,.0035],
    ["HbA1c",.0233,.0013,-.0124,.0010,.0033],
    ["Alcohol frequency",-.0031,.0169,.0002,-.0022,.0029],
    ["Total protein",.0024,-.0023,.0044,.0055,.0025],
    ["Hypertension history",.0000,-.0054,.0052,.0040,.0010],
    ["Sex",-.0027,-.0003,.0022,.0019,.0003],
    ["Ever alcohol",.0000,.0006,.0000,-.0019,-.0003],
    ["Smoked ≥100 cigarettes",-.0025,-.0021,.0005,.0014,-.0007],
    ["Diabetes history",.0020,-.0048,-.0045,-.0036,-.0027],
], columns=["Feature","Decision Tree","Logistic Regression","Random Forest","XGBoost","Mean importance"])

gaps = pd.DataFrame([
    ["Logistic Regression",.8085,.7943,.0141,.4450,.4285,.0165],
    ["Decision Tree",.8016,.7230,.0786,.4783,.3042,.1741],
    ["Random Forest",.9647,.7951,.1696,.8200,.4276,.3924],
    ["XGBoost",.8731,.7963,.0768,.6078,.4257,.1821],
], columns=["Model","Train ROC-AUC","CV ROC-AUC","ROC-AUC gap","Train AP","CV AP","AP gap"])

reduced = pd.DataFrame([
    ["Logistic Regression","25 features",.7425,.2753,.7060,.3958,.7909,.4243,.0511],
    ["Logistic Regression","20 features",.7383,.2715,.7039,.3914,.7925,.4239,.0489],
    ["Decision Tree","25 features",.8260,.2873,.3089,.2974,.6025,.1716,.0118],
    ["Decision Tree","20 features",.8188,.2621,.2795,.2696,.5856,.1596,.0124],
    ["Random Forest","25 features",.8879,.6679,.1239,.2086,.7777,.4121,.0384],
    ["Random Forest","20 features",.8904,.6910,.1534,.2492,.7824,.4110,.0434],
    ["XGBoost","25 features",.8716,.4461,.2878,.3489,.7605,.3757,.0166],
    ["XGBoost","20 features",.8724,.4553,.3215,.3765,.7511,.3684,.0345],
], columns=["Model","Feature set","Accuracy","Precision","Recall","F1","ROC-AUC","AP","AP SD"])


def paired(df, group, series, value, key, colors=(SLATE,BLUE), height=345):
    fig=go.Figure()
    for i, (name, part) in enumerate(df.groupby(series, sort=False)):
        fig.add_bar(name=str(name), x=part[group], y=part[value],
                    marker_color=colors[i % len(colors)],
                    text=[f"{v:.3f}" for v in part[value]], textposition="outside",
                    cliponaxis=False, hovertemplate="%{x}<br>"+str(name)+": %{y:.4f}<extra></extra>")
    fig.update_layout(barmode="group", yaxis=dict(range=[0,1.08], title=value))
    chart(fig,key,height)


def curve_data():
    p=ROOT/"assets"/"performance_curves.json"
    if not p.exists():
        return None
    try:
        d=json.loads(p.read_text(encoding="utf-8"))
        assert d["n_test"] == 998 and d["positive_count"] == 119
        assert d["confusion_matrix"] == [[667,212],[35,84]]
        assert abs(d["roc_auc"]-.7968)<.0001 and abs(d["average_precision"]-.4729)<.0001
        # File must describe this exact saved model artifact.
        artifact_hash=hashlib.sha256((ROOT/"HepatoGuard_Model.pkl").read_bytes()).hexdigest()
        assert d["model_sha256"] == artifact_hash
        for x,y in [("fpr","tpr"),("recall","precision")]:
            assert len(d[x])==len(d[y]) and len(d[x])>=2
            assert all(math.isfinite(v) and 0<=v<=1 for v in d[x]+d[y])
        return d
    except (OSError,ValueError,TypeError,KeyError,AssertionError):
        return None


tabs = st.tabs(["Final evaluation", "Model comparison", "Class imbalance", "Threshold optimization", "Feature importance", "Generalization"])

with tabs[0]:
    note("<strong>Final model:</strong> tuned Logistic Regression · 25 inputs · decision threshold 0.3864 · held-out evaluation: 998 records")
    kpis([
        ("0.7968","ROC-AUC","Held-out test"),
        ("70.59%","Sensitivity / recall","84 of 119 positives detected"),
        ("0.4729","Average precision","Held-out test"),
        ("75.25%","Accuracy","751 of 998 classified correctly")
    ])
    a,b=st.columns([1,1.25],gap="medium")
    with a:
        with st.container(border=True,key="mp_card_matrix"):
            heading("Confusion matrix")
            z=[[TN,FP],[FN,TP]]
            fig=go.Figure(go.Heatmap(z=z,x=["Predicted No","Predicted Yes"],y=["Actual No","Actual Yes"],
                colorscale=[[0,"#EFF6FF"],[1,NAVY]],showscale=False,
                text=[[f"{TN}<br>True negatives",f"{FP}<br>False positives"],[f"{FN}<br>False negatives",f"{TP}<br>True positives"]],
                hovertemplate="%{y}<br>%{x}<br>Count: %{z}<extra></extra>"))
            # Explicit text colors for contrast at both ends of the scale.
            for i,row in enumerate(z):
                for j,v in enumerate(row):
                    fig.add_annotation(x=["Predicted No","Predicted Yes"][j],y=["Actual No","Actual Yes"][i],
                        text=f"<b>{v}</b><br>"+[["True negatives","False positives"],["False negatives","True positives"]][i][j],
                        showarrow=False,font=dict(size=15,color="white" if v>400 else NAVY))
            fig.update_yaxes(autorange="reversed")
            chart(fig,"mp_cm",290)
            st.caption("Correct classifications: 751 · Incorrect classifications: 247 · False negatives: 35.")
    with b:
        with st.container(border=True,key="mp_card_report"):
            heading("Classification report")
            no_p=TN/(TN+FN); no_r=TN/(TN+FP); no_f1=2*TN/(2*TN+FN+FP)
            yes_p=test["Precision"]; yes_r=test["Recall"]; yes_f1=test["F1"]
            rpt=pd.DataFrame([
                ["No",no_p,no_r,no_f1,879],["Yes",yes_p,yes_r,yes_f1,119],
                ["Macro avg",(no_p+yes_p)/2,(no_r+yes_r)/2,(no_f1+yes_f1)/2,998],
                ["Weighted avg",(879*no_p+119*yes_p)/998,(879*no_r+119*yes_r)/998,(879*no_f1+119*yes_f1)/998,998],
            ],columns=["Class","Precision","Recall","F1","Support"])
            frame(rpt)
            kpis([(f'{test["Specificity"]:.2%}',"Specificity","Negative-class recall"),
                  (f'{test["Precision"]:.2%}',"Precision","Positive predictions correct"),
                  (f'{test["F1"]:.4f}',"F1-score","Precision–recall balance"),
                  (f'{test["F2"]:.4f}',"F2-score","Recall emphasized")])
    note("The all-negative baseline would achieve 88.08% accuracy but detect none of the 119 positives. Accuracy alone is misleading for this imbalanced target.",True)
    heading("Discrimination curves")
    d=curve_data()
    if d is None:
        st.info("ROC and precision–recall curves require the verified performance_curves.json export from the original test split and deployed model. No curve points have been estimated.")
    else:
        a,b=st.columns(2)
        with a:
            with st.container(border=True,key="mp_card_roc"):
                heading("ROC curve")
                fig=go.Figure()
                fig.add_scatter(x=[0,1],y=[0,1],mode="lines",name="Chance",line=dict(color=SLATE,dash="dash"))
                fig.add_scatter(x=d["fpr"],y=d["tpr"],mode="lines",name=f"AUC {d['roc_auc']:.4f}",line=dict(color=BLUE,width=3))
                fig.add_scatter(x=[FP/(TN+FP)],y=[TP/(TP+FN)],mode="markers",name="Selected threshold",marker=dict(color=AMBER,size=11))
                fig.update_xaxes(title="False positive rate",range=[0,1]);fig.update_yaxes(title="True positive rate",range=[0,1])
                chart(fig,"mp_roc",340)
        with b:
            with st.container(border=True,key="mp_card_pr"):
                heading("Precision–recall curve")
                fig=go.Figure()
                fig.add_scatter(x=[0,1],y=[119/998]*2,mode="lines",name="Positive prevalence",line=dict(color=SLATE,dash="dash"))
                fig.add_scatter(x=d["recall"],y=d["precision"],mode="lines",name=f"AP {d['average_precision']:.4f}",line=dict(color=BLUE,width=3,shape="hv"))
                fig.add_scatter(x=[test["Recall"]],y=[test["Precision"]],mode="markers",name="Selected threshold",marker=dict(color=AMBER,size=11))
                fig.update_xaxes(title="Recall",range=[0,1]);fig.update_yaxes(title="Precision",range=[0,1])
                chart(fig,"mp_pr",340)
        st.caption("Actual held-out score curves; AP is average precision, not trapezoidal PR area. The operating point was selected on training out-of-fold scores, not the test set.")
    with st.expander("Held-out benchmark: Logistic Regression versus Random Forest"):
        table=pd.DataFrame([["Logistic Regression",*test.values(),.7968,.4729,84,212,35],
                            ["Random Forest",*rf.values(),.7827,.4460,82,224,37]],
            columns=["Model",*test.keys(),"ROC-AUC","AP","TP","FP","FN"])
        frame(table)
        st.caption("Logistic Regression was selected before examining the held-out test results. Random Forest was evaluated as a secondary benchmark.")

with tabs[1]:
    note("Development data only · 5-fold stratified cross-validation · 25 features · each model's preferred weighting strategy.")
    with st.container(border=True,key="mp_card_comparison"):
        a,b=st.columns([2,1])
        with a: heading("Baseline versus tuned models")
        with b: metric=st.selectbox("Compare by",["AP","ROC-AUC","Recall","F1","Precision","Accuracy"],key="mp_comp_metric")
        comp=pd.concat([baseline.assign(Stage="Baseline"),tuned.assign(Stage="Tuned")],ignore_index=True)
        paired(comp,"Model","Stage",metric,"mp_comparison")
        st.caption("Mean CV scores; threshold-dependent scores here use the default classification rule. Tuning CV is internal development evidence, not an independent test.")
    a,b=st.columns(2)
    with a:
        heading("Preferred baseline strategies")
        frame(baseline)
    with b:
        heading("After hyperparameter tuning")
        frame(tuned)
    with st.expander("Hyperparameter search methodology"):
        st.write("GridSearchCV: Logistic Regression and Decision Tree. RandomizedSearchCV: Random Forest and XGBoost. Stratified five-fold validation and pipeline-based preprocessing were used.")
    note("<strong>Selection:</strong> Logistic Regression achieved the highest tuned mean CV AP (0.4285), narrowly ahead of Random Forest (0.4276) and XGBoost (0.4257). The differences are small; the generalization gap and simplicity also informed selection.")

with tabs[2]:
    kpis([("4,987","Participants","After data cleaning"),("595","Positive labels","11.93% of full dataset"),
          ("4,392","Negative labels","88.07% of full dataset"),("5 folds","Stratified CV","Training partition only")])
    a,b=st.columns([1,1.7])
    with a:
        with st.container(border=True,key="mp_card_imbalance"):
            heading("Class distribution")
            fig=go.Figure(go.Pie(labels=["No","Yes"],values=[4392,595],hole=.62,
                marker=dict(colors=[BLUE,AMBER]),textinfo="percent",sort=False))
            fig.add_annotation(text="<b>4,987</b><br>records",showarrow=False,font=dict(size=18))
            chart(fig,"mp_distribution",300)
            frame(pd.DataFrame([["Training",3513,476,3989],["Test",879,119,998]],columns=["Split","No","Yes","Total"]))
    with b:
        with st.container(border=True,key="mp_card_weight"):
            heading("Effect of class weighting")
            measure=st.selectbox("Compare weighting strategies",["Recall","AP","Precision","F1","Specificity","ROC-AUC","Accuracy"],key="mp_weight_metric")
            paired(weights,"Model","Strategy",measure,"mp_weight",colors=(SLATE,BLUE),height=350)
            st.caption("Baseline mean CV scores. Weighting is not guaranteed to improve minority-class detection for every estimator.")
    note("For Logistic Regression, class weighting increased mean CV recall from 16.59% to 70.60%, while reducing accuracy and precision. AP changed only slightly (0.4232 to 0.4243).")
    

with tabs[3]:
    note("Thresholds optimized using pooled out-of-fold predictions on the 3,989 training records. F2 gives recall more weight than precision; it does not establish a clinically optimal cutoff.")
    model_name=st.selectbox("Select model",MODELS,key="mp_threshold_model")
    sub=thresholds[thresholds["Model"]==model_name].reset_index(drop=True)
    before,after=sub.iloc[0],sub.iloc[1]
    kpis([(f'{after["Threshold"]:.4f}',"Selected cutoff","Default: 0.5000"),
          (f'{after["Recall"]:.2%}',"Optimized recall",f'Before: {before["Recall"]:.2%}'),
          (f'{after["F2"]:.4f}',"Optimized F2",f'Before: {before["F2"]:.4f}'),
          (str(int(before["FN"]-after["FN"])),"Fewer false negatives",f'{int(before["FN"])} → {int(after["FN"])}')])
    a,b=st.columns([1.3,1])
    with a:
        with st.container(border=True,key="mp_card_threshold_metrics"):
            heading("Operating-point trade-off")
            fields=["Precision","Recall","F1","F2","Specificity"]
            fig=go.Figure()
            for i,row in sub.iterrows():
                fig.add_bar(x=fields,y=[row[x] for x in fields],name=row["Threshold strategy"],marker_color=[SLATE,BLUE][i],
                    text=[f'{row[x]:.3f}' for x in fields],textposition="outside",cliponaxis=False)
            fig.update_layout(barmode="group",yaxis=dict(range=[0,1.1],title="Score"))
            chart(fig,"mp_threshold_metrics",345)
    with b:
        with st.container(border=True,key="mp_card_threshold_counts"):
            heading("Prediction count changes")
            fig=go.Figure()
            for i,row in sub.iterrows():
                fig.add_bar(x=["True positives","False positives","False negatives"],y=[row["TP"],row["FP"],row["FN"]],
                    name=row["Threshold strategy"],marker_color=[SLATE,BLUE][i],text=[row["TP"],row["FP"],row["FN"]],textposition="outside",cliponaxis=False)
            fig.update_layout(barmode="group",yaxis=dict(title="Records"))
            chart(fig,"mp_threshold_counts",345)
    note("A lower threshold can identify more positives at the cost of more false positives. These are observed values at two operating points; they are not an interpolated threshold curve.")
    with st.expander("Full out-of-fold threshold comparison"): frame(thresholds)

with tabs[4]:
    note("Grouped permutation importance on development data: mean decrease in average precision when a feature is shuffled. Higher values indicate greater measured model reliance; they do not establish causation.")
    a,b=st.columns([2,1])
    with a: choice=st.selectbox("Importance view",["Mean importance",*MODELS],key="mp_imp_view")
    with b: n=st.select_slider("Features displayed",options=[5,10,15,20,25],value=10,key="mp_imp_count")
    a,b=st.columns([1,1.2])
    with a:
        with st.container(border=True,key="mp_card_importance"):
            heading("Ranked predictive features")
            ranked=importance.nlargest(n,choice).sort_values(choice,ascending=True)
            vals=ranked[choice]
            fig=go.Figure(go.Bar(x=vals,y=ranked["Feature"],orientation="h",
                marker_color=[BLUE if v>=0 else AMBER for v in vals],text=[f"{v:.4f}" for v in vals],
                textposition="auto",hovertemplate="%{y}: %{x:.4f}<extra></extra>"))
            fig.update_xaxes(title="Decrease in average precision")
            chart(fig,"mp_importance",max(335,n*24+75))
    with b:
        with st.container(border=True,key="mp_card_heatmap"):
            heading("Importance across models")
            mat=importance.nlargest(n,"Mean importance")
            cols=["Decision Tree","Logistic Regression","Random Forest","XGBoost"]
            fig=go.Figure(go.Heatmap(z=mat[cols].values,x=["DT","LR","RF","XGB"],y=mat["Feature"],
                colorscale=[[0,"#F59E0B"],[.15,"#F0F5FF"],[1,BLUE]],zmin=-.025,zmax=.17,
                colorbar=dict(title="Δ AP"),hovertemplate="%{y}<br>%{x}: %{z:.4f}<extra></extra>"))
            fig.update_yaxes(autorange="reversed")
            chart(fig,"mp_imp_heatmap",max(335,n*24+75))
            st.caption("DT: Decision Tree · LR: Logistic Regression · RF: Random Forest · XGB: XGBoost.")
    with st.expander("All 25 permutation importance values"): frame(importance)
    with st.container(border=True,key="mp_card_reduced"):
        heading("25 versus 20 features")
        metric=st.selectbox("Feature-set comparison metric",["AP","ROC-AUC","Recall","F1","Accuracy","Precision"],key="mp_reduced_metric")
        paired(reduced,"Model","Feature set",metric,"mp_reduced",colors=(BLUE,SLATE))
        st.caption("Baseline 5-fold CV comparison; all 25 features retained. Reduced feature sets did not show a consistent AP improvement.")

with tabs[5]:
    note("Training–validation gaps from tuned model development. Larger gaps can indicate overfitting; small gaps do not guarantee external validity.")
    a,b=st.columns([1.35,1])
    with a:
        with st.container(border=True,key="mp_card_generalization"):
            heading("Training versus cross-validation")
            metric=st.selectbox("Generalization metric",["AP","ROC-AUC"],key="mp_gap_metric")
            fig=go.Figure()
            for label,color in [("Train",SLATE),("CV",BLUE)]:
                fig.add_bar(x=gaps["Model"],y=gaps[f"{label} {metric}"],name=label,marker_color=color,
                    text=[f"{v:.3f}" for v in gaps[f"{label} {metric}"]],textposition="outside",cliponaxis=False)
            fig.update_layout(barmode="group",yaxis=dict(range=[0,1.1],title=metric))
            chart(fig,"mp_train_vs_cv",365)
    with b:
        with st.container(border=True,key="mp_card_gaps"):
            heading("Generalization gap")
            ordered=gaps.sort_values(f"{metric} gap",ascending=True)
            fig=go.Figure(go.Bar(x=ordered[f"{metric} gap"],y=ordered["Model"],orientation="h",
                marker_color=[BLUE if m=="Logistic Regression" else AMBER for m in ordered["Model"]],
                text=[f"{v:.4f}" for v in ordered[f"{metric} gap"]],textposition="outside",cliponaxis=False))
            fig.update_xaxes(title="Training minus CV score",range=[0,max(.05,ordered[f"{metric} gap"].max()*1.22)])
            chart(fig,"mp_gap",365)
    frame(gaps)
    heading("Why Logistic Regression was selected")
    kpis([("0.4285","Mean CV AP","Highest tuned AP, narrow margin"),
          ("0.0165","AP generalization gap","Smallest observed gap"),
          ("0.0141","ROC-AUC gap","Smallest observed gap"),
          ("25","Input features","Original feature set retained")])
    note("The selection balanced comparable discrimination, a smaller training–validation gap, and model simplicity before the test comparison. Random Forest had a slightly higher optimized out-of-fold F2-score (0.5550 versus 0.5423), but substantially larger training–CV AP gap.")
    with st.expander("Evaluation protocol and limitations",expanded=True):
        st.markdown(
            "- The final target is a cross-sectional NHANES elastography screening proxy (LUXSMED > 8 kPa), not a clinical diagnosis or future onset.\n"
            "- 3,989 training records and 998 held-out test records; internal 5-fold stratified CV.\n"
            "- Tuning and threshold selection used training data; CV estimates following model selection may be optimistic.\n"
            "- Learning-curve points are not reproduced here because the original numerical arrays were not exported. Training–CV gaps are shown instead.\n"
            "- No independent external validation or probability calibration. Reported performance describes this analysis sample, not guaranteed clinical performance or nationally representative estimates."
        )

st.html('<div class="mp-note"><strong>Research &amp; Educational Notice:</strong> All metrics describe this research dataset and evaluation protocol. They do not establish clinical diagnostic validity.</div>')
