clear all
clear matrix
cls 
/*------------------------------------------------------------------------**

    PROYECTO DE INVESTIGACIÓN: EDUCACIÓN UNIVERSITARIA EN EL PERÚ
    Periodo de análisis: 1996 - 2024

    Etapa 03: Análisis exploratorio de datos (EDA)

    Objetivo:
    Construir indicadores y analizar las transformaciones de la población
    universitaria peruana en sus dimensiones institucional, académica,
    demográfica y territorial.

    Fuentes de información:
        - I Censo Nacional Universitario, 1996 (INEI).
        - II Censo Nacional Universitario, 2010 (INEI).
        - Registros administrativos TUNI, 2024-I (SUNEDU).
	
**------------------------------------------------------------------------*/


** Rutas
gl project "D:\Daniel_Pajita\1_Proyectos\Research\Educacion\educacion-universitaria-peru"
gl censo96 "$project\2_Datos\Censo_1996"
gl censo10 "$project\2_Datos\Censo_2010"
gl tuni	   "$project\2_Datos\TUNI_2020_2025"	
gl base	   "$project\2_Datos"	


** Abrir bases de datos
{
local ruta1996 "$censo96"
local ruta2010 "$censo10"
local ruta2024 "$tuni"

foreach anio in 1996 2010 2024 {
    foreach nivel in pregrado posgrado {
        import delimited "`ruta`anio''\BD_`nivel'_`anio'.txt", clear delimiter("|") varnames(1) case(lower)
        ** Estandarizar variables
        recast str20 nivel_academico
        cap tostring anio_ingreso, replace
        cap tostring anios_desde_ingreso, replace		
        recast str20 anio_ingreso
        recast str20 anios_desde_ingreso	
		** Borrar algunas variables a modificar
		drop codigo_departamento_nacimiento codigo_departamento_estudios
        ** Guardar base temporal
        tempfile BD_`nivel'_`anio'
        saveold `BD_`nivel'_`anio''
    }
}
}


** Integrar bases de datos
{
use `BD_pregrado_1996', clear
foreach anio in 1996 2010 2024 {
    foreach nivel in pregrado posgrado {
        if !(`anio' == 1996 & "`nivel'" == "pregrado") {
            append using `BD_`nivel'_`anio''
        }
    }
}
}


** Construcción de Indicadores
{
	

** 01. Institucional x Académica
*========================================*
{

** Índice de Herfindahl-Hirschman (IHH)
{
    * Variables temporales
    tempvar valido matricula_celda marca
    tempvar total_universidad total_campo
    tempvar aporte_academico aporte_institucional

    * Identificar registros válidos
    gen byte `valido' = !missing(anio, nivel_academico, codigo_inei, codigo_grupo_3, matriculados) & matriculados > 0

    replace `valido' = 0 if nombre_grupo_1  == "Sin clasificación"
    replace `valido' = 0 if nombre_grupo_3  == "Sin clasificación"
    replace `valido' = 0 if nivel_academico == "Sin información"

    * Matrícula por universidad y campo detallado
    bysort anio nivel_academico codigo_inei codigo_grupo_3: egen double `matricula_celda' = total(matriculados) if `valido'

    * Identificar una observación por universidad y campo detallado
    egen byte `marca' = tag(anio nivel_academico codigo_inei codigo_grupo_3) if `valido'


    ** IHH académico
    *----------------------------------------*
	{
    * Matrícula total de la universidad
    bysort anio nivel_academico codigo_inei: egen double `total_universidad' = total(matriculados) if `valido'

    * Participación al cuadrado de cada campo detallado
    gen double `aporte_academico' = (`matricula_celda' / `total_universidad')^2 if `marca' == 1

    * Índice de concentración académica
    bysort anio nivel_academico codigo_inei: egen double ihh_academico = total(`aporte_academico') if `valido'
	}

    ** IHH institucional
    *----------------------------------------*
	{
    * Matrícula total del campo detallado
    bysort anio nivel_academico codigo_grupo_3: egen double `total_campo' = total(matriculados) if `valido'

    * Participación al cuadrado de cada universidad
    gen double `aporte_institucional' = (`matricula_celda' / `total_campo')^2 if `marca' == 1

    * Índice de concentración institucional
    bysort anio nivel_academico codigo_grupo_3: egen double ihh_institucional = total(`aporte_institucional') if `valido'

    * Eliminar variables temporales
    drop `valido' `matricula_celda' `marca' `total_universidad' `total_campo' `aporte_academico' `aporte_institucional'
	}
	
}


** Tabla 1: IHH académico promedio nacional
preserve
    keep if !missing(ihh_academico)
    collapse (firstnm) ihh_academico, by(anio nivel_academico codigo_inei)
    table anio nivel_academico, stat(mean ihh_academico) nformat(%5.3f) nototals
restore


** Tabla 1.1: IHH académico por tipo de constitución
preserve
    keep if !missing(ihh_academico)
    collapse (firstnm) ihh_academico, by(anio nivel_academico codigo_inei tipo_constitucion)
    table (anio tipo_constitucion) (nivel_academico), stat(mean ihh_academico) nformat(%5.3f) nototals
restore


** Tabla 1.2: IHH académico por universidad
preserve
    keep if !missing(ihh_academico)
    collapse (firstnm) ihh_academico, by(anio nivel_academico codigo_inei nombre_universidad)
    table (nivel_academico nombre_universidad) (anio), stat(mean ihh_academico) nformat(%5.3f) nototals
restore


** Tabla 2: IHH institucional promedio nacional
preserve
    keep if !missing(ihh_institucional)
    collapse (firstnm) ihh_institucional, by(anio nivel_academico codigo_grupo_3)
    table anio nivel_academico, stat(mean ihh_institucional) nformat(%5.3f) nototals
restore


** Tabla 2.1: IHH institucional por campo amplio
preserve
    keep if !missing(ihh_institucional)
    collapse (firstnm) ihh_institucional, by(anio nivel_academico codigo_grupo_1 nombre_grupo_1 codigo_grupo_3)
    table (nivel_academico nombre_grupo_1) (anio), stat(mean ihh_institucional) nformat(%5.3f) nototals
restore


** Tabla 2.2: IHH institucional por campo detallado
preserve
    keep if !missing(ihh_institucional)
    collapse (firstnm) ihh_institucional, by(anio nivel_academico codigo_grupo_3 nombre_grupo_3)
    table (nivel_academico nombre_grupo_3) (anio), stat(mean ihh_institucional) nformat(%5.3f) nototals
restore

}



** 02. Institucional x Territorial
*========================================*


** 03. Académica x Territorial
*========================================*


** 04. Académica x Demográfica
*========================================*


** 05. Institucional x Demográfica
*========================================*


** 06. Demográfica x Territorial
*========================================*


** 07. Institucional x Trayectoria
*========================================*


** 08. Académica x Trayectoria
*========================================*


** 09. Demográfica x Trayectoria
*========================================*


** 10. Territorial x Trayectoria
*========================================*


	
}




** Etiquetar variables
{
lab var anio                     "Año de información"
lab var codigo_inei              "Código de identificación de la universidad (INEI)"
lab var nombre_universidad       "Nombre de la universidad"
lab var tipo_constitucion        "Tipo de constitución de la universidad"
lab var fecha_entidad            "Fecha de creación de la universidad"
lab var antiguedad_entidad       "Antigüedad de la universidad (años)"
lab var nivel_academico          "Nivel académico"
lab var codigo_grupo_1           "Código del campo amplio de educación"
lab var nombre_grupo_1           "Nombre del campo amplio de educación"
lab var codigo_grupo_3           "Código del campo detallado de educación"
lab var nombre_grupo_3           "Nombre del campo detallado de educación"
lab var sexo                     "Sexo del estudiante"
lab var edad                     "Edad del estudiante (años)"
lab var grupo_edad               "Grupo de edad del estudiante"
lab var departamento_nacimiento  "Departamento de nacimiento"
lab var departamento_estudios    "Departamento de estudios"
lab var movilidad_nacional       "Movilidad territorial nacional"
lab var anio_ingreso             "Año de ingreso a la universidad"
lab var anios_desde_ingreso      "Años transcurridos desde el ingreso"
lab var grupo_anios_desde_ingreso "Grupo de años transcurridos desde el ingreso"
lab var matriculados             "Número de estudiantes matriculados"

lab var ihh_academico     "IHH de concentración académica de la matrícula"
lab var ihh_institucional "IHH de concentración institucional de la matrícula"



}
	

** Guardar base de datos consolidada
{
label data "Matrícula universitaria en el Perú: 1996, 2010 y 2024"
saveold "$base\BD_matricula_universitaria.dta", replace
}
	