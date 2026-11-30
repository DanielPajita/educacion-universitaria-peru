# Paquetes e instalación
paquetes <- c("haven", "dplyr", "ggplot2", "survey")
invisible(lapply(paquetes, \(p) if (!require(p, character.only = TRUE)) install.packages(p)))
invisible(lapply(paquetes, library, character.only = TRUE))

# Carpetas y rutas de trabajo
Proyect <- "D:/Daniel_Pajita/1_Proyectos/Research/Educacion superior"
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
    pobreza = as.numeric(pobreza),
    anio = as.numeric(anio),
    conglome = as.numeric(conglome),
    estrato = as.numeric(estrato),
    factora07 = as.numeric(factora07)
  )

# Definir diseno muestral:
enaho_svy <- enaho %>%
  filter(
    !is.na(factora07),
    factora07 > 0,
    !is.na(conglome),
    !is.na(estrato)
  )

# Filtrar poblacion del indicador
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
    !is.na(pobreza) &
    pobreza %in% c(1, 2, 3)
)

# Calcular media e IC 95% por anio y cuartil
tm_pobreza_ci <- svyby(
  ~r_matr,
  ~anio + pobreza,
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
    pobreza = factor(
      pobreza,
      levels = c(1, 2, 3),
      labels = c("Pobreza extrema", "Pobre no extremo", "No pobre")
    )
  ) %>%
  arrange(pobreza, anio)

# Grafico de lineas con bandas de confianza
p <- ggplot(
  tm_pobreza_ci,
  aes(
    x = anio,
    y = r_matr,
    color = pobreza,
    fill = pobreza,
    linetype = pobreza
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
      "Pobreza extrema" = "#1B3A5F",
      "Pobre no extremo" = "#993333",
      "No pobre" = "#5A5A5A"
    )
  ) +
  scale_fill_manual(
    values = c(
      "Pobreza extrema" = "#1B3A5F",
      "Pobre no extremo" = "#993333",
      "No pobre" = "#5A5A5A"
    )
  ) +
  scale_linetype_manual(
    values = c(
      "Pobreza extrema" = "solid",
      "Pobre no extremo" = "dashed",
      "No pobre" = "longdash"
    )
  ) +
  scale_x_continuous(
    breaks = 2004:2025,
    labels = c("2004", sprintf("%02d", 5:24), "2025")
  ) +
  scale_y_continuous(
    breaks = seq(-5, 40, 5),
    limits = c(-5, 40)
  ) +
  labs(
    title = "Perú: Tasa de matrícula universitaria por pobreza, 2004-2025",
    subtitle = "(Porcentaje de personas de 17 a 24 años)\nLínea = media, banda = intervalo de confianza al 95%",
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
ggsave(filename = file.path(Rgraph, "TM_pobreza_CI_R.jpg"), plot = p, width = 8, height = 5.6, dpi = 300)