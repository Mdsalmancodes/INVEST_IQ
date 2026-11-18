"use client";

import { Card } from "@investiq/ui";
import { motion } from "motion/react";

/**
 * MLModels — showcases the authoritative models evaluated by the platform.
 * Active directional consensus uses 4 models: XGBoost (35%), Random Forest (30%),
 * LSTM (20%), and ARIMA (15%). Prophet and FinBERT serve specialized auxiliary roles:
 * Prophet provides multi-horizon trajectory decomposition (0% consensus weight), and
 * FinBERT provides financial NLP news sentiment gating (0% consensus weight).
 */
const MODELS = [
  { name: "XGBoost", type: "Ensemble Classifier", weight: 0.35, isConsensus: true, description: "Gradient-boosted decision trees for directional feature gating" },
  { name: "Random Forest", type: "Bagged Ensemble", weight: 0.30, isConsensus: true, description: "Non-linear multi-tree pattern recognition across technical indicators" },
  { name: "LSTM", type: "Deep Recurrent Network", weight: 0.20, isConsensus: true, description: "Sequential price memory and temporal dependency modeling" },
  { name: "ARIMA", type: "Stochastic Time-Series", weight: 0.15, isConsensus: true, description: "Rolling 1-step autoregressive integrated moving average trend" },
  { name: "Prophet", type: "Additive Decomposition", weight: 0.0, isConsensus: false, description: "Independent experimental multi-horizon forecast (0% directional consensus weight)" },
  { name: "FinBERT", type: "Transformer NLP", weight: 0.0, isConsensus: false, description: "Auxiliary financial news headline sentiment scoring (0% directional consensus weight)" },
] as const;

export function MLModels() {
  return (
    <section id="ml-models" className="px-4 py-20">
      <div className="mx-auto max-w-6xl">
        <div className="mb-12 text-center">
          <h2 className="text-3xl font-bold text-text-primary sm:text-4xl">
            Hybrid Multi-Model Intelligence Architecture
          </h2>
          <p className="mx-auto mt-3 max-w-2xl text-text-secondary">
            Four weighted directional consensus models combined with auxiliary multi-horizon time-series forecasting and NLP sentiment gating.
          </p>
        </div>

        <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {MODELS.map((model, i) => (
            <motion.div
              key={model.name}
              initial={{ opacity: 0, scale: 0.95 }}
              whileInView={{ opacity: 1, scale: 1 }}
              viewport={{ once: true, margin: "-60px" }}
              transition={{ duration: 0.4, delay: i * 0.06 }}
            >
              <Card className="h-full flex flex-col justify-between">
                <div>
                  <div className="flex items-start justify-between">
                    <div>
                      <h3 className="text-lg font-semibold text-text-primary">{model.name}</h3>
                      <span className="text-xs text-text-secondary">{model.type}</span>
                    </div>
                    <span className={`rounded-full px-2.5 py-1 text-xs font-semibold ${
                      model.isConsensus
                        ? "bg-primary/10 text-primary border border-primary/20"
                        : "bg-cyan-950/40 text-cyan-300 border border-cyan-500/20"
                    }`}>
                      {model.isConsensus ? `${Math.round(model.weight * 100)}% Weight` : "Auxiliary"}
                    </span>
                  </div>
                  <p className="mt-3 text-sm text-text-secondary">{model.description}</p>
                </div>
                <div className="mt-4">
                  <div className="flex justify-between text-[11px] font-mono text-text-secondary mb-1">
                    <span>{model.isConsensus ? "Consensus Contribution" : "Specialized Role"}</span>
                    <span>{model.isConsensus ? `${Math.round(model.weight * 100)}%` : "0% (Decoupled)"}</span>
                  </div>
                  <div className="h-1.5 w-full overflow-hidden rounded-full bg-primary/10">
                    <motion.div
                      className={`h-full rounded-full ${model.isConsensus ? "bg-primary" : "bg-cyan-500/40"}`}
                      initial={{ width: 0 }}
                      whileInView={{ width: model.isConsensus ? `${model.weight * 100 * 2.5}%` : "10%" }}
                      viewport={{ once: true }}
                      transition={{ duration: 0.8, delay: 0.2 + i * 0.06, ease: "easeOut" }}
                    />
                  </div>
                </div>
              </Card>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  );
}
