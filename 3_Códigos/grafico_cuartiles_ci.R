# Paquetes e instalación
paquetes <- c("haven", "dplyr", "ggplot2", "survey")
invisible(lapply(paquetes, \(p) if (!require(p, character.only = TRUE)) install.packages(p)))
invisible(lapply(paquetes, library, character.only = TRUE))

# Carpetas y rutas de trabajo
Proyect <- "D:/Daniel_Pajita/1_Proyectos/Research/Educacion/Educacion superior"
Rimput  <- file.path(Proyect, "1_BD/2_analiticas")
Rtable  <- file.path(Proyect, "4_Salidas/1_tablas")
Rgraph  <- file.path(Proyect, "4_Salidas/2_graficos")
Rmodel  <- file.path(Proyect, "4_Salidas/3_modelos")
Ranexo  <- file.path(Proyect, "4_Salidas/4_anexos")
Rscript <- file.path(Proyect, "3_Script/1_preparar_bases/enaho")

# Cargar base
enaho <- read_dta(file.path(Rimput, "enaho-2004_2025.dta"))

# Crear tasa de matricula
enaho <- enaho %>%
  mutate(
    r_matr = matri_pre * 100,
    cuartil_gas = as.numeric(cuartil_gas),
    aniorec = as.numeric(aniorec),
    conglome = as.numeric(conglome),
    estrato = as.numeric(estrato),
    factora07 = as.numeric(factora07)
  )

# Limpiar observaciones sin informacion necesaria para el diseno muestral
enaho_svy <- enaho %>%
  filter(
    !is.na(factora07),
    factora07 > 0,
    !is.na(conglome),
    !is.na(estrato)
  )

# Definir diseno muestral
options(survey.lonely.psu = "adjust")
diseno_enaho <- svydesign(
  ids = ~conglome,
  strata = ~estrato,
  weights = ~factora07,
  data = enaho_svy,
  nest = TRUE
)

# Filtrar poblacion del indicador
diseno_tm <- subset(
  diseno_enaho,
  edad >= 17 &
    edad <= 24 &
    !(mes %in% c("01", "02", "03")) &
    !is.na(r_matr) &
    !is.na(cuartil_gas) &
    cuartil_gas %in% c(1, 2, 3, 4)
)

# Calcular media e IC 95% por anio y cuartil
tm_cuartiles_ci <- svyby(
  ~r_matr,
  ~aniorec + cuartil_gas,
  design = diseno_tm,
  FUN = svymean,
  vartype = c("se", "ci"),
  level = 0.95,
  na.rm = TRUE,
  keep.names = FALSE
) %>%
  as_tibble() %>%
  rename(
    ci_low = ci_l,
    ci_high = ci_u
  ) %>%
  mutate(
    cuartil_gas = factor(
      cuartil_gas,
      levels = c(1, 2, 3, 4),
      labels = c("Cuartil 1", "C2", "C3", "Cuartil 4")
    )
  ) %>%
  arrange(cuartil_gas, aniorec)

# Grafico de lineas con bandas de confianza
p <- ggplot(
  tm_cuartiles_ci,
  aes(
    x = aniorec,
    y = r_matr,
    color = cuartil_gas,
    fill = cuartil_gas,
    linetype = cuartil_gas
  )
) +
  geom_ribbon(
    aes(ymin = ci_low, ymax = ci_high),
    alpha = 0.22,
    color = NA
  ) +
  geom_line(linewidth = 1.15) +
  geom_point(size = 1.8) +
  scale_color_manual(
    values = c(
      "Cuartil 1" = "#1B3A5F",
      "C2" = "#993333",
      "C3" = "#4C7246",
      "Cuartil 4" = "#5A5A5A"
    )
  ) +
  scale_fill_manual(
    values = c(
      "Cuartil 1" = "#1B3A5F",
      "C2" = "#993333",
      "C3" = "#4C7246",
      "Cuartil 4" = "#5A5A5A"
    )
  ) +
  scale_linetype_manual(
    values = c(
      "Cuartil 1" = "solid",
      "C2" = "dashed",
      "C3" = "dotted",
      "Cuartil 4" = "longdash"
    )
  ) +
  scale_x_continuous(
    breaks = 2004:2025,
    labels = c("2004", sprintf("%02d", 5:24), "2025")
  ) +
  scale_y_continuous(
    breaks = seq(0, 60, 5),
    limits = c(0, 60)
  ) +
  labs(
    title = "Perú: Tasa de matrícula universitaria por cuartil de gasto, 2004-2025",
    subtitle = "(Porcentaje de personas de 17 a 24 años)\n Línea = media, banda = intervalo de confianza al 95%",
    x = NULL,
    y = NULL,
    color = NULL,
    fill = NULL,
    linetype = NULL,
    caption = "Nota: El indicador considera solo a personas con secundaria completa hasta superior universitaria incompleta.\nFuente: INEI - ENAHO, 2004-2025 (segundo a cuarto trimestre). Elaboración propia."
  ) +
  theme_minimal(base_family = "Arial", base_size = 12) +
  theme(
    legend.position = "bottom",
    panel.grid.minor = element_blank(),
    plot.title = element_text(size = 14, color = "#0D0D0D"),
    plot.subtitle = element_text(size = 10, color = "gray35"),
    plot.caption = element_text(size = 8, color = "gray45", hjust = 0),
    axis.title = element_blank()
  )

# Mostrar grafico
p

# Guardar grafico
ggsave(filename = file.path(Rgraph, "TM_Cuartiles_CI_R.jpg"), plot = p, width = 8, height = 5.6, dpi = 300)
