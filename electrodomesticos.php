<?php
class Electrodomestico {
    private $nombre;
    private $potencia; // kW
    private $horasUsoDiario;
    private $precioKWh; // precio por kilovatio-hora
    
    // Constructor
    public function __construct($nombre, $potencia, $horasUsoDiario, $precioKWh) {
        $this->nombre = $nombre;
        $this->potencia = $potencia;
        $this->horasUsoDiario = $horasUsoDiario;
        $this->precioKWh = $precioKWh;
    }
    
    // Método para calcular el costo de consumo diario
    public function calcularCostoConsumo() {
        // Fórmula: potencia (kW) * horas de uso * precio por kWh
        return $this->potencia * $this->horasUsoDiario * $this->precioKWh;
    }
    
    // Método para mostrar el costo formateado
    public function mostrarCostoConsumo() {
        $costo = $this->calcularCostoConsumo();
        echo "El costo diario de consumo del " . $this->nombre . " es: $" . number_format($costo, 2) . "\n <br>";
    }
}

// Crear una tele y una heladera
$televisor = new Electrodomestico("televisor", 0.1, 5, 0.18);
$heladera = new Electrodomestico(nombre: "Heladera", potencia: 0.15, horasUsoDiario: 20, precioKWh: 0.18);

// Mostrar el costo de consumo

$televisor->mostrarCostoConsumo();
$heladera->mostrarCostoConsumo();

// O alternativamente, calcular y mostrar directamente
// $costo = $televisor->calcularCostoConsumo();
// echo "Costo total de consumo: $" . number_format($costo, 2);
?>