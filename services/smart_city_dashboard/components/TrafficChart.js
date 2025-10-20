import { Line } from 'react-chartjs-2';
import { Chart as ChartJS, CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip, Legend } from 'chart.js';

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip, Legend);

// Gerçek bir uygulamada bu veriler periyodik olarak API'den çekilmelidir.
const data = {
  labels: ['08:00', '08:05', '08:10', '08:15', '08:20', '08:25', '08:30'],
  datasets: [
    {
      label: 'Toplam Araç Sayısı',
      data: [370, 390, 388, 315, 450, 410, 395], // Simüle edilmiş toplu veri
      borderColor: 'rgb(54, 162, 235)',
      backgroundColor: 'rgba(54, 162, 235, 0.5)',
      tension: 0.3
    },
  ],
};
const options = { responsive: true, plugins: { legend: { position: 'top' }}};

export function TrafficChart() {
  return <Line options={options} data={data} />;
}