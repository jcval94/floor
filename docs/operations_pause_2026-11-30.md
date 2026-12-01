# Decisión operativa: FLOOR en modo investigación bajo demanda

**Fecha:** 2026-11-30 · **Base auditada:** `f7975f96792b2e721083d102c76538cce1fa2e23` · **Alcance:** disparadores de GitHub Actions y protección de recuperaciones manuales.  
**Decisión:** suspender toda ejecución autónoma de mercado/investigación costosa hasta justificar su utilidad científica. Conservar CI, código, datos, histórico y experimentación deliberada. No es un cierre del proyecto ni una autorización de trading. La pausa entra en vigor al fusionar el PR en main.

## Evidencia y justificación

- [Muestra de Actions](https://github.com/jcval94/floor/actions): las 100 ejecuciones más recientes al auditar el 30-nov abarcaban desde 25-nov UTC. Watchdog 34 (29 éxito, 5 canceladas); Pages 27 (26 éxito, 1 fallo); monitoring 15 (11 éxito, 4 fallos); intraday 6 (2 éxito, 4 fallos); EOD 7 (6 fallos, 1 éxito sin cierre); strategy_live 6 éxitos, incluido un skip. En conjunto, esos seis workflows representaron 95/100 runs. No son mediciones de gasto ni de rentabilidad.
- [EOD fallido](https://github.com/jcval94/floor/actions/runs/46098816900): el cierre del 27-nov se omitió por `close_window_missed` (515 minutos de retraso). El [único EOD verde de la muestra](https://github.com/jcval94/floor/actions/runs/45930141996) omitió procesamiento por mercado cerrado. [Strategy Live](https://github.com/jcval94/floor/actions/runs/46104674129) también omitió su procesamiento en su última ejecución.
- [Incidente #248](https://github.com/jcval94/floor/issues/248) y Releases: último base oficial de Strategy League visible del 14-oct; no se acredita continuidad posterior. El ledger binario no fue revalidado en esta auditoría.
- [Replay de estrategias](ai-lab/evidence-strategies.json): 28 sesiones, GOOGL y MSFT, 61 bps round trip. Mean Reversion y Breakout: cero operaciones y 0% neto; SPY -0.61%, equal weight -3.71%. Permanecer en efectivo no demuestra alpha. No hay OOS verificado.
- [Modelos W1](ai-lab/evidence-frozen.json): 84 observaciones, MAE piso champion 2.115% vs dummy 2.123%; techo 1.535% vs 1.814%. Evidencia de reconstrucción retrospectiva, no validación OOS certificada.
- [E2E aislado del 29-nov](https://github.com/jcval94/floor/actions/runs/46319119509): 51 instrumentos, 50 forecasts y una sesión de liga aislada. Se conserva para diagnósticos deliberados; no recuperó producción. [AI Lab](ai-lab/okr.md) conserva 24 herramientas MCP locales y experimentación reproducible, con Slack real y acceso remoto pendientes.

## Inventario y decisión por workflow

| Workflow | Estado después de merge | Motivo |
| --- | --- | --- |
| ci | Automático: push/main, PR/main; también manual | Mantener regresiones, contratos, lint, tipos, cobertura y Pages dry-run. |
| eod | Manual, legado pausado | Cierres oficiales sin continuidad; no seguir reintentando sin resolver #248. |
| intraday_engine | Manual, legado pausado | Alta frecuencia y fallos; no hay estrategia validada que justifique checkpoints. |
| strategy_live | Manual, legado pausado | Shadow observacional y base oficial obsoleta; no constituye evidencia prospectiva nueva. |
| monitoring | Manual, legado pausado | Sin operación continua que monitorear; elimina cron y workflow_run. |
| scheduler_watchdog | Manual, confirmación reforzada | Elimina el cron, la malla de recuperación y los pushes que relanzaban otros workflows. |
| pages | Manual | Elimina publicación por cascada o cambio de archivos; conservar construcción auditada y publicación deliberada. |
| pages_source_guard | Manual, confirmación reforzada | Elimina redeploy incondicional por push; despachador legado. |
| historical_eod_backfill | Manual, confirmación reforzada | Recuperación excepcional de dos sesiones, nunca por cambio accidental de request. |
| runtime_checkpoint_repair | Manual, confirmación reforzada | Evitar disparos indirectos del motor intradía; conserva validación de solicitud. |
| retrain_assessment | Manual, legado pausado | Sin ventaja financiera demostrada ni operación diaria que sostener. |
| retrain_execute | Manual, legado pausado | No promocionar champions por push; conserva confirmaciones originales. |
| strategy_league_bootstrap | Manual, legado pausado | No iniciar/reiniciar una epoch por push; conserva confirmación de league_id. |
| e2e_yahoo_pages_audit | Manual | E2E exitoso pero descarga cinco años, genera forecasts y usa Chromium; ejecutar cuando haya una hipótesis o cambio relevante. |
| capital_challenger_tournament | Manual | Investigación potencialmente útil; evitar ejecución por commit de request. |
| research_strategy_closeout | Manual | Investigación aislada; evitar trabajo pesado en PRs y pushes. |
| retrospective_replay | Manual | Replay deliberado, no por push de rama histórica. |
| robust_range_v3 | Manual | Benchmark/modelo útil bajo demanda; CI conserva pruebas unitarias y contratos. |
| walk_forward_oos | Manual | Conservar evaluación científica, eliminar ejecución por cambios de request. |
| ingest | Manual, ya lo era | Preservar actualización de mercado independiente; escribe runtime, por lo que no se habilita cron sin contrato/validación. |
| experimento_db_audit | Manual, sin cambios | Auditoría de SQLite bajo demanda. |
| manual_retrain_backtest_report | Manual, sin cambios | Backtesting deliberado. |
| manual_train_all_models | Manual, sin cambios | Entrenamiento de investigación, no promoción. |
| manual_compact_git_history | Manual, sin cambios | Mantenimiento excepcional y destructivo; confirmación previa existente, no ejecutar como parte de esta pausa. |

18 workflows pierden sus disparadores no manuales, cinco ya eran manuales y CI queda como único workflow con disparadores automáticos. Dependabot y procesos externos a estos 24 archivos no se cambian. No se afirma ahorro monetario medido; el objetivo es eliminar ejecuciones automáticas sin utilidad demostrada.

Los cuatro despachadores/recuperaciones excepcionales indicados requieren introducir `RESUME_LEGACY` en `confirm_legacy_run` y sus jobs comprueban el valor. Un dispatch deliberado de cualquier otro workflow legado puede escribir estado o despachar Pages; **no debe ejecutarse durante esta pausa sin autorización específica y revisión de sus efectos**. El cambio no sustituye los guards financieros existentes ni los deshabilita. No se ejecuta ninguna recuperación, promoción o trading desde este PR.

## Alcance de la preservación

- No borrar Releases, SQLite, modelos, ledgers, artifacts, estrategias, cron históricos en Git ni commits. No cambiar configuración de riesgo, costes, epoch, broker o champions.
- No reinterpretar la pausa como una sesión oficial completada: v11 conserva su estado incompleto. Dashboard desplegado anterior es histórico/obsoleto; no se genera una publicación para simular vigencia.
- No agregar cron a ingest sin probar su independencia y contrato de escritura. Para investigación usar ingest/experimentos bajo demanda, preferiblemente aislados. AI Lab, MCP y CI siguen disponibles según sus limitaciones actuales.
- No fusionar este cambio con una reactivación de la liga ni con el PR #268.

## Validación y criterio de aceptación

1. Los 24 YAML conservan sus definiciones; solo CI tiene eventos distintos de workflow_dispatch. Los cuatro controles reforzados requieren confirmación en todos sus jobs. Se añade una prueba que interpreta YAML y detecta reintroducción de disparadores.
2. CI debe pasar en el PR; las pruebas históricas de cron/fanout se actualizan a la política pausada, sin eliminar las comprobaciones de guardas de mercado, costos, frescura, idempotencia, persistencia o publicación.
3. Tras fusionar, verificar en Actions que no haya nuevos runs programados/por cascada de los 18 workflows. Las ejecuciones ya encoladas antes de la fusión no se cancelan automáticamente: revisar y cancelar las que aún estén activas si corresponde. Dependabot, CI y servicios externos pueden seguir generando actividad.
4. Verificar que no se modificaron Releases ni artefactos financieros. El PR no realiza llamadas de ejecución ni escritura de estado productivo. El sitio no se actualiza automáticamente.

## Criterios de reactivación y rollback

No reactivar por número de tests ni por dashboards verdes. Exigir investigación temporal fuera de muestra, número suficiente de operaciones, retorno neto positivo y exceso frente a SPY/equal weight tras 61 bps, estabilidad y revisión de drawdown/turnover. El contrato v11 ya exige al menos 63 sesiones, 10 trades, Sharpe >=0.5 y drawdown absoluto <=15% para considerar promoción; son mínimos, no garantías. Cualquier nueva epoch debe aprobarse y preservar separada la serie interrumpida. Para operación continua, resolver #248/#253/#259 y acreditar los cierres consecutivos/recuperación definidos allí. Para AI Lab, mantener #261 como investigación independiente, bajo demanda y sin gastos nuevos.

Rollback de código: PR explícito restaurando los disparadores de la base auditada o revert del commit de pausa, con una revisión nueva de los eventos que se reactivan. No hacer rollback automático: volverían a encenderse las cascadas. No se promete recuperación de sesiones perdidas por revertir código.
