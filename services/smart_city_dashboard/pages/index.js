import Head from 'next/head';
import { TrafficChart } from '../components/TrafficChart';
import { EnvironmentChart } from '../components/EnvironmentChart';

export default function Home() {
  return (
    <div style={{ fontFamily: 'Arial, sans-serif', padding: '20px', backgroundColor: '#f4f6f9' }}>
      <Head>
        <title>Akıllı Şehir Yönetim Paneli</title>
      </Head>

      <header style={{ textAlign: 'center', marginBottom: '40px', color: '#333' }}>
        <h1>Akıllı Şehir Yönetim Paneli</h1>
        <p style={{color: '#666'}}>Trafik ve Çevre Verilerinin Anlık İzlenmesi</p>
      </header>

      <main style={{ display: 'flex', flexWrap: 'wrap', gap: '30px', justifyContent: 'center' }}>
        <section style={{ width: '100%', maxWidth: '600px', backgroundColor: 'white', borderRadius: '8px', boxShadow: '0 4px 8px rgba(0,0,0,0.1)', padding: '20px' }}>
          <h2 style={{borderBottom: '2px solid #eee', paddingBottom: '10px'}}>Anlık Trafik Yoğunluğu</h2>
          <TrafficChart />
        </section>
        <section style={{ width: '100%', maxWidth: '600px', backgroundColor: 'white', borderRadius: '8px', boxShadow: '0 4px 8px rgba(0,0,0,0.1)', padding: '20px' }}>
          <h2 style={{borderBottom: '2px solid #eee', paddingBottom: '10px'}}>Anlık Hava Kalitesi (PM2.5)</h2>
          <EnvironmentChart />
        </section>
      </main>
    </div>
  );
}