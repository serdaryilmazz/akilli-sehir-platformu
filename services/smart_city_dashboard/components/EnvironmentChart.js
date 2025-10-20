import { Bar } from 'react-chartjs-2';
import { Chart as ChartJS, CategoryScale, LinearScale, BarElement, Title, Tooltip, Legend } from 'chart.js';

ChartJS.register(CategoryScale, LinearScale, BarElement, Title, Tooltip, Legend);

// Gerçek bir uygulamada bu veriler periyodik olarak API'den çekilmelidir.
const data = {
    labels: ['Sensor ECS-001', 'Sensor ECS-002', 'Sensor ECS-003'],
    datasets: [
      {
        label: 'PM2.5 Değeri (µg/m³)',
        data: [34.5, 47.2, 23.0],
        backgroundColor: [
            'rgba(75, 192, 192, 0.6)',
            'rgba(255, 99, 132, 0.6)',
            'rgba(255, 206, 86, 0.6)',
        ],
        borderColor: [
            'rgba(75, 192, 192, 1)',
            'rgba(255, 99, 132, 1)',
            'rgba(255, 206, 86, 1)',
        ],
        borderWidth: 1,
      },
    ],
  };
  const options = { responsive: true, plugins: { legend: { display: false }}};

export function EnvironmentChart() {
    return <Bar options={options} data={data} />;
}