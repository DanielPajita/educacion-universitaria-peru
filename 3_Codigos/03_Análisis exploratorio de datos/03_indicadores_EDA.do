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
** 01. Institucional x Académica
*========================================*


** Índice de Herfindahl-Hirschman (IHH)
{
foreach g in 1 3 {

    * Variables temporales
    tempvar valido matricula_celda marca
    tempvar total_universidad total_campo
    tempvar aporte_academico aporte_institucional


	* Identificar registros válidos
gen byte `valido' = !missing(anio, nivel_academico, codigo_inei, codigo_grupo_`g', nombre_grupo_`g', matriculados) & matriculados > 0

	* Excluir campos de educación sin clasificación
	replace `valido' = 0 if ustrlower(ustrtrim(nombre_grupo_`g')) == "sin clasificación"

	* Excluir niveles académicos sin información
	replace `valido' = 0 if ustrlower(ustrtrim(nivel_academico)) == "sin información"
		
	
	
    * Matrícula por universidad y campo de educación
    bysort anio nivel_academico codigo_inei codigo_grupo_`g': egen double `matricula_celda' = total(matriculados) if `valido'

    * Identificar una observación por universidad y campo
    egen byte `marca' = tag(anio nivel_academico codigo_inei codigo_grupo_`g') if `valido'
	
	
    ** IHH académico
    *----------------------------------------*

    * Matrícula total de la universidad
    bysort anio nivel_academico codigo_inei: egen double `total_universidad' = total(matriculados) if `valido'

    * Participación al cuadrado de cada campo de educación
    gen double `aporte_academico' = (`matricula_celda' / `total_universidad')^2  if `marca' == 1 & `valido'

    * Índice de concentración académica
    bysort anio nivel_academico codigo_inei: egen double ihh_academico_g`g' = total(`aporte_academico') if `valido'
	
	
    ** IHH institucional
    *----------------------------------------*

    * Matrícula total del campo de educación
    bysort anio nivel_academico codigo_grupo_`g': egen double `total_campo' = total(matriculados) if `valido'

    * Participación al cuadrado de cada universidad
    gen double `aporte_institucional' = (`matricula_celda' / `total_campo')^2 if `marca' == 1 & `valido'

	* Índice de concentración institucional
	bysort anio nivel_academico codigo_grupo_`g': egen double ihh_institucional_g`g' = total(`aporte_institucional') if `valido'

    * Eliminar variables temporales
    drop `valido' `matricula_celda' `marca' `total_universidad' `total_campo' `aporte_academico' `aporte_institucional'
}


** Tabla 1: IHH académico entre universidades
preserve
	collapse (firstnm) ihh_academico_g1 ihh_academico_g3, by(anio nivel_academico codigo_inei)
	table anio nivel_academico, stat(mean ihh_academico_g1) stat(mean ihh_academico_g3) nformat(%5.3f)
restore


** Tabla 1.1: IHH académico por tipo de constitución
preserve
	collapse (firstnm) ihh_academico_g1 ihh_academico_g3, by(anio nivel_academico tipo_constitucion codigo_inei)
	table (anio tipo_constitucion) (nivel_academico), stat(mean ihh_academico_g1) stat(mean ihh_academico_g3) nformat(%5.3f)
restore


** Tabla 1.2: Número de universidades consideradas en el IHH
preserve
    collapse (firstnm) ihh_academico_g1 ihh_academico_g3, by(anio nivel_academico tipo_constitucion codigo_inei)
    table (anio tipo_constitucion) (nivel_academico), stat(count ihh_academico_g1) stat(count ihh_academico_g3)
restore


** Tabla 1.3: Universidades societarias en 1996
preserve
    keep if anio == 1996 & nivel_academico == "Pregrado"
    keep if strpos(ustrlower(tipo_constitucion), "societaria") > 0
    keep if !missing(ihh_academico_g1)
    bysort codigo_inei: keep if _n == 1
    list codigo_inei nombre_universidad fecha_entidad tipo_constitucion ihh_academico_g1 ihh_academico_g3, noobs
restore




** Tabla 2: IHH institucional por campo amplio
preserve
	collapse (firstnm) ihh_institucional_g1, by(anio nivel_academico codigo_grupo_1)
	table anio nivel_academico, stat(mean ihh_institucional_g1) nformat(%5.3f)
restore


** Tabla 2.1: IHH institucional por campo amplio
preserve
    keep if nivel_academico == "Pregrado"
    drop if nombre_grupo_1 == "Sin clasificación"
    collapse (firstnm) ihh_institucional_g1, by(anio codigo_grupo_1)
    table anio, stat(mean ihh_institucional_g1) stat(count ihh_institucional_g1) nformat(%5.3f) nototals
restore



** Tabla 3: IHH institucional por campo detallado
preserve
	collapse (firstnm) ihh_institucional_g3, by(anio nivel_academico codigo_grupo_3)
	table anio nivel_academico, stat(mean ihh_institucional_g3) nformat(%5.3f)
restore




}





	
	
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

lab var ihh_academico_g1     "IHH académico por campo amplio"
lab var ihh_academico_g3     "IHH académico por campo detallado"
lab var ihh_institucional_g1 "IHH institucional por campo amplio"
lab var ihh_institucional_g3 "IHH institucional por campo detallado"

}
	

** Guardar base de datos consolidada
{
label data "Matrícula universitaria en el Perú: 1996, 2010 y 2024"
saveold "$base\BD_matricula_universitaria.dta", replace
}
	