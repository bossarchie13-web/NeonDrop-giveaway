from flask import Flask, render_template_string

app = Flask(__name__)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Avatar Gallery (75 Users)</title>
  <style>
    * {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }

    body {
      background-color: #0b0d12;
      color: #f3f4f6;
      font-family: "Segoe UI", Tahoma, Geneva, Verdana, sans-serif;
      padding: 28px 18px;
    }

    .container {
      max-width: 1200px;
      margin: 0 auto;
    }

    header {
      text-align: center;
      margin-bottom: 24px;
    }

    header h1 {
      font-size: 1.8rem;
      color: #00ff66;
      text-shadow: 0 0 12px rgba(0, 255, 102, 0.25);
      margin-bottom: 6px;
    }

    header p {
      color: #a1a1aa;
      font-size: 0.95rem;
    }

    .toolbar {
      display: flex;
      justify-content: center;
      margin-bottom: 24px;
    }

    .search-input {
      width: 100%;
      max-width: 420px;
      padding: 11px 16px;
      border-radius: 10px;
      border: 1px solid #2a2f3d;
      background-color: #141822;
      color: #ffffff;
      font-size: 0.95rem;
      outline: none;
      transition: border-color 0.2s, box-shadow 0.2s;
    }

    .search-input:focus {
      border-color: #BF00FF;
      box-shadow: 0 0 0 3px rgba(191, 0, 255, 0.2);
    }

    .grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(155px, 1fr));
      gap: 16px;
    }

    .card {
      background-color: #141822;
      border: 1px solid #232838;
      border-radius: 12px;
      padding: 14px 10px;
      text-align: center;
      transition: transform 0.18s ease, border-color 0.18s ease, box-shadow 0.18s ease;
    }

    .card:hover {
      transform: translateY(-3px);
      border-color: #00ffff;
      box-shadow: 0 6px 18px rgba(0, 255, 255, 0.12);
    }

    .card img {
      width: 96px;
      height: 96px;
      object-fit: cover;
      border-radius: 50%;
      border: 2px solid #BF00FF;
      background-color: #0b0d12;
      margin-bottom: 10px;
    }

    .username {
      font-size: 0.9rem;
      font-weight: 600;
      color: #00ff66;
      word-break: break-word;
    }

    .empty-state {
      display: none;
      text-align: center;
      color: #9ca3af;
      margin-top: 30px;
      font-size: 1rem;
    }
  </style>
</head>
<body>
  <div class="container">
    <header>
      <h1>Avatar Showcase</h1>
      <p>Showing <span id="visible-count">75</span> of 75 users</p>
    </header>

    <div class="toolbar">
      <input
        type="text"
        id="searchInput"
        class="search-input"
        placeholder="Search username..."
        autocomplete="off"
      />
    </div>

    <div class="grid" id="userGrid">
      <div class="card" data-name="kayden_68">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-722B14AEFF94AC1125FE4A7A3A8DB3B2-Png/150/150/AvatarHeadshot/Png/noFilter" alt="kayden_68" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">kayden_68</div>
      </div>
      <div class="card" data-name="ian_819">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-567234D0B96BB6ACB09643EB60AFC3C1-Png/150/150/AvatarHeadshot/Png/noFilter" alt="Ian_819" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">Ian_819</div>
      </div>
      <div class="card" data-name="elena_t">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-679E4116DA4BA646EBBBA1C8948AE8C3-Png/150/150/AvatarHeadshot/Png/noFilter" alt="elena_t" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">elena_t</div>
      </div>
      <div class="card" data-name="raelynn_l">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-CA40B703BD27EE57C2739C421EE49E78-Png/150/150/AvatarHeadshot/Png/noFilter" alt="raelynn_l" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">raelynn_l</div>
      </div>
      <div class="card" data-name="stella_b">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-177D123BD3CD0424BCC1FF727E3ED93D-Png/150/150/AvatarHeadshot/Png/noFilter" alt="stella_b" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">stella_b</div>
      </div>
      <div class="card" data-name="jaxon_95">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-10416DB8BE78A5B479C8682F09C8E4DA-Png/150/150/AvatarHeadshot/Png/noFilter" alt="jaxon_95" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">jaxon_95</div>
      </div>
      <div class="card" data-name="axel_2019">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-B16EBC87941553353AB19C5AA8243D50-Png/150/150/AvatarHeadshot/Png/noFilter" alt="axel_2019" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">axel_2019</div>
      </div>
      <div class="card" data-name="naomi_h">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-6772A4DB39BA50810DB394B52084CE7B-Png/150/150/AvatarHeadshot/Png/noFilter" alt="naomi_h" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">naomi_h</div>
      </div>
      <div class="card" data-name="amelia_g">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-27FFAB9FD73FC3DD98D7188CCB82CC3D-Png/150/150/AvatarHeadshot/Png/noFilter" alt="Amelia_g" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">Amelia_g</div>
      </div>
      <div class="card" data-name="kinsley_p">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-4CA63262CBDDABD64BDFE0C6F2F8EB7D-Png/150/150/AvatarHeadshot/Png/noFilter" alt="kinsley_p" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">kinsley_p</div>
      </div>
      <div class="card" data-name="khloe_c">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-7906592D1E1A8254AC66C813248B2AE3-Png/150/150/AvatarHeadshot/Png/noFilter" alt="Khloe_C" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">Khloe_C</div>
      </div>
      <div class="card" data-name="caleb_2022">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-EF5559689D46722A219DF9B6888EDF7A-Png/150/150/AvatarHeadshot/Png/noFilter" alt="caleb_2022" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">caleb_2022</div>
      </div>
      <div class="card" data-name="everett_405">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-F110A52D17CEA0CFA2501E64839CB911-Png/150/150/AvatarHeadshot/Png/noFilter" alt="Everett_405" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">Everett_405</div>
      </div>
      <div class="card" data-name="connor_2017">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-003FBE483829B746455D59D58D391787-Png/150/150/AvatarHeadshot/Png/noFilter" alt="Connor_2017" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">Connor_2017</div>
      </div>
      <div class="card" data-name="ivy_n">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-6CB0C831000DFE2BD4F98378E31D1BA8-Png/150/150/AvatarHeadshot/Png/noFilter" alt="ivy_n" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">ivy_n</div>
      </div>
      <div class="card" data-name="beau_45">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-1F66B74EEF843C37FAC40A8A5B4438B0-Png/150/150/AvatarHeadshot/Png/noFilter" alt="Beau_45" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">Beau_45</div>
      </div>
      <div class="card" data-name="brooklyn_q">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-88EC260CD1819940679F541486922C21-Png/150/150/AvatarHeadshot/Png/noFilter" alt="Brooklyn_Q" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">Brooklyn_Q</div>
      </div>
      <div class="card" data-name="piper_b">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-C8D45BBFA52E01BA632C28DEA0B43279-Png/150/150/AvatarHeadshot/Png/noFilter" alt="piper_b" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">piper_b</div>
      </div>
      <div class="card" data-name="jace_26">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-2E77A68152780D414F668AF4ED99A675-Png/150/150/AvatarHeadshot/Png/noFilter" alt="jace_26" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">jace_26</div>
      </div>
      <div class="card" data-name="cora_m">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-0FFD7EBE13717AAB0EA2C5B13F971478-Png/150/150/AvatarHeadshot/Png/noFilter" alt="Cora_m" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">Cora_m</div>
      </div>
      <div class="card" data-name="sienna_w">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-5C057C0FD81BD0734702E0774C0A3E2A-Png/150/150/AvatarHeadshot/Png/noFilter" alt="sienna_w" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">sienna_w</div>
      </div>
      <div class="card" data-name="clara_k">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-594A4C422BCA19F001351398A444AE17-Png/150/150/AvatarHeadshot/Png/noFilter" alt="clara_k" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">clara_k</div>
      </div>
      <div class="card" data-name="landon_808">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-BA1B9D72D637A0D49E4D0CA93B4A4298-Png/150/150/AvatarHeadshot/Png/noFilter" alt="landon_808" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">landon_808</div>
      </div>
      <div class="card" data-name="marianna_v">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-B268F65059BC0E48E917BDC00155BE2A-Png/150/150/AvatarHeadshot/Png/noFilter" alt="Marianna_V" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">Marianna_V</div>
      </div>
      <div class="card" data-name="claire_d">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-B93D3FD807C2382EF4D1D919FED132D1-Png/150/150/AvatarHeadshot/Png/noFilter" alt="Claire_D" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">Claire_D</div>
      </div>
      <div class="card" data-name="ruby_y">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-C5FC2984F36F63CEAE375216AAD907CD-Png/150/150/AvatarHeadshot/Png/noFilter" alt="Ruby_Y" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">Ruby_Y</div>
      </div>
      <div class="card" data-name="anna_c">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-0FFD7EBE13717AAB0EA2C5B13F971478-Png/150/150/AvatarHeadshot/Png/noFilter" alt="Anna_C" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">Anna_C</div>
      </div>
      <div class="card" data-name="carson_61">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-64D3D8C3021F7E8442CCA2825051A87A-Png/150/150/AvatarHeadshot/Png/noFilter" alt="carson_61" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">carson_61</div>
      </div>
      <div class="card" data-name="lydia_j">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-DBA423E4AFD976DEDF14868D8183097A-Png/150/150/AvatarHeadshot/Png/noFilter" alt="lydia_j" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">lydia_j</div>
      </div>
      <div class="card" data-name="madelyn_f">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-558FB046530852F7EE2DDF96094D8B06-Png/150/150/AvatarHeadshot/Png/noFilter" alt="madelyn_f" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">madelyn_f</div>
      </div>
      <div class="card" data-name="brody_34">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-1B8732336B2C77C8CCAF1E4B6E0FD95C-Png/150/150/AvatarHeadshot/Png/noFilter" alt="Brody_34" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">Brody_34</div>
      </div>
      <div class="card" data-name="roman_63">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-B16EBC87941553353AB19C5AA8243D50-Png/150/150/AvatarHeadshot/Png/noFilter" alt="Roman_63" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">Roman_63</div>
      </div>
      <div class="card" data-name="lincoln_23">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-80C872ADC9DE16CC4DD4E64C6B565051-Png/150/150/AvatarHeadshot/Png/noFilter" alt="lincoln_23" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">lincoln_23</div>
      </div>
      <div class="card" data-name="cameron_29">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-A1DFA018BF40CDD076F8E4CA979B7390-Png/150/150/AvatarHeadshot/Png/noFilter" alt="Cameron_29" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">Cameron_29</div>
      </div>
      <div class="card" data-name="ryder_49">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-14B39CBFE7DE3A53E71E85E40CBAC151-Png/150/150/AvatarHeadshot/Png/noFilter" alt="ryder_49" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">ryder_49</div>
      </div>
      <div class="card" data-name="zayden_85">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-B5F134515A6CE7A152A0F3AE835F8488-Png/150/150/AvatarHeadshot/Png/noFilter" alt="zayden_85" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">zayden_85</div>
      </div>
      <div class="card" data-name="delilah_z">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-DBA423E4AFD976DEDF14868D8183097A-Png/150/150/AvatarHeadshot/Png/noFilter" alt="Delilah_z" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">Delilah_z</div>
      </div>
      <div class="card" data-name="cooper_76">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-C1A7DD269D889EA78E70A5D1B5772901-Png/150/150/AvatarHeadshot/Png/noFilter" alt="Cooper_76" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">Cooper_76</div>
      </div>
      <div class="card" data-name="aubrey_r">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-DC8425CFB8E048A7AAF1BD04CE3D3E33-Png/150/150/AvatarHeadshot/Png/noFilter" alt="aubrey_r" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">aubrey_r</div>
      </div>
      <div class="card" data-name="quinn_y">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-521E7BBA3681F3A5BC013DF01CD5F909-Png/150/150/AvatarHeadshot/Png/noFilter" alt="Quinn_y" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">Quinn_y</div>
      </div>
      <div class="card" data-name="hannah_m">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-DBA423E4AFD976DEDF14868D8183097A-Png/150/150/AvatarHeadshot/Png/noFilter" alt="hannah_m" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">hannah_m</div>
      </div>
      <div class="card" data-name="colton_12">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-64D3D8C3021F7E8442CCA2825051A87A-Png/150/150/AvatarHeadshot/Png/noFilter" alt="colton_12" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">colton_12</div>
      </div>
      <div class="card" data-name="hudson_87">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-51E47F0C53DA3A617158586DF73B1236-Png/150/150/AvatarHeadshot/Png/noFilter" alt="Hudson_87" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">Hudson_87</div>
      </div>
      <div class="card" data-name="natalie_w">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-1F8BE648DC7F3BE38CF887DE569A0EC9-Png/150/150/AvatarHeadshot/Png/noFilter" alt="natalie_w" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">natalie_w</div>
      </div>
      <div class="card" data-name="valentina_d">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-0FFD7EBE13717AAB0EA2C5B13F971478-Png/150/150/AvatarHeadshot/Png/noFilter" alt="valentina_d" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">valentina_d</div>
      </div>
      <div class="card" data-name="jax_309">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-F665B6386CE1C89A70E19C7E1A8591CE-Png/150/150/AvatarHeadshot/Png/noFilter" alt="Jax_309" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">Jax_309</div>
      </div>
      <div class="card" data-name="easton_2024">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-A8C7DB4A0660458CBE1860A72F08848D-Png/150/150/AvatarHeadshot/Png/noFilter" alt="Easton_2024" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">Easton_2024</div>
      </div>
      <div class="card" data-name="alivia_r">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-2810E8D1D5A2359A8457BE4F2839EB52-Png/150/150/AvatarHeadshot/Png/noFilter" alt="Alivia_R" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">Alivia_R</div>
      </div>
      <div class="card" data-name="leah_v">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-683968A520E830D3304F8DACDF0E50CD-Png/150/150/AvatarHeadshot/Png/noFilter" alt="leah_v" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">leah_v</div>
      </div>
      <div class="card" data-name="ezra_58">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-E17DF36356AC03B9BCEE0C123C6C1A4B-Png/150/150/AvatarHeadshot/Png/noFilter" alt="EZRA_58" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">EZRA_58</div>
      </div>
      <div class="card" data-name="eva_g">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-AEFE5B3DF1D2C430501A325172E979BE-Png/150/150/AvatarHeadshot/Png/noFilter" alt="eva_g" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">eva_g</div>
      </div>
      <div class="card" data-name="audrey_k">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-0FFD7EBE13717AAB0EA2C5B13F971478-Png/150/150/AvatarHeadshot/Png/noFilter" alt="audrey_k" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">audrey_k</div>
      </div>
      <div class="card" data-name="adrian_55">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-C16BE31B5A403C45279B3FF5533980E9-Png/150/150/AvatarHeadshot/Png/noFilter" alt="Adrian_55" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">Adrian_55</div>
      </div>
      <div class="card" data-name="jordan_84">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-C46D82C359BA9EE77543741AF94731F6-Png/150/150/AvatarHeadshot/Png/noFilter" alt="Jordan_84" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">Jordan_84</div>
      </div>
      <div class="card" data-name="nolan_38">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-534D39B364BBB6730AFC37A502E961EF-Png/150/150/AvatarHeadshot/Png/noFilter" alt="nolan_38" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">nolan_38</div>
      </div>
      <div class="card" data-name="tyler_2019">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-8DBE4F3A76F34B8A44913CB7A255BE13-Png/150/150/AvatarHeadshot/Png/noFilter" alt="tyler_2019" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">tyler_2019</div>
      </div>
      <div class="card" data-name="silas_97">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-BA1B9D72D637A0D49E4D0CA93B4A4298-Png/150/150/AvatarHeadshot/Png/noFilter" alt="Silas_97" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">Silas_97</div>
      </div>
      <div class="card" data-name="bentley_680">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-78C2C6082507CBDA742014677C82486A-Png/150/150/AvatarHeadshot/Png/noFilter" alt="Bentley_680" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">Bentley_680</div>
      </div>
      <div class="card" data-name="hunter_990">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-BF016F1E1BC64469995A306F945F25F0-Png/150/150/AvatarHeadshot/Png/noFilter" alt="Hunter_990" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">Hunter_990</div>
      </div>
      <div class="card" data-name="isaiah_64">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-B4D396C9BD5015FEB27E446FC40A2A60-Png/150/150/AvatarHeadshot/Png/noFilter" alt="Isaiah_64" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">Isaiah_64</div>
      </div>
      <div class="card" data-name="christian_91">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-003FBE483829B746455D59D58D391787-Png/150/150/AvatarHeadshot/Png/noFilter" alt="christian_91" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">christian_91</div>
      </div>
      <div class="card" data-name="bella_t">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-2810E8D1D5A2359A8457BE4F2839EB52-Png/150/150/AvatarHeadshot/Png/noFilter" alt="Bella_T" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">Bella_T</div>
      </div>
      <div class="card" data-name="eden_j">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-ACA703DE96824B6800BA69DD50E958EB-Png/150/150/AvatarHeadshot/Png/noFilter" alt="eden_j" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">eden_j</div>
      </div>
      <div class="card" data-name="miles_2022">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-A76309F6E6D4A796851EFEF9DB579AEC-Png/150/150/AvatarHeadshot/Png/noFilter" alt="Miles_2022" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">Miles_2022</div>
      </div>
      <div class="card" data-name="allison_p">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-BE1D371BCE6F351A00B24858ECB23A50-Png/150/150/AvatarHeadshot/Png/noFilter" alt="allison_p" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">allison_p</div>
      </div>
      <div class="card" data-name="brayden_75">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-7B30F1927719322E5F7B5675AEC38D9B-Png/150/150/AvatarHeadshot/Png/noFilter" alt="Brayden_75" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">Brayden_75</div>
      </div>
      <div class="card" data-name="weston_509">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-F3B45B1FCC2A3FB74F3C7A2DBDE977A2-Png/150/150/AvatarHeadshot/Png/noFilter" alt="Weston_509" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">Weston_509</div>
      </div>
      <div class="card" data-name="kingston_72">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-59AB200D165952B0835228969A23F815-Png/150/150/AvatarHeadshot/Png/noFilter" alt="KINGSTON_72" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">KINGSTON_72</div>
      </div>
      <div class="card" data-name="asher_112">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-D4771DC086CD5852426DAFA02D176F7B-Png/150/150/AvatarHeadshot/Png/noFilter" alt="Asher_112" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">Asher_112</div>
      </div>
      <div class="card" data-name="brandon_x21">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-863949D36457142F8CC22A5689FEC52B-Png/150/150/AvatarHeadshot/Png/noFilter" alt="Brandon_X21" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">Brandon_X21</div>
      </div>
      <div class="card" data-name="claire_z">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-6600541CC00FEBC304F02F4AECCFDC63-Png/150/150/AvatarHeadshot/Png/noFilter" alt="Claire_Z" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">Claire_Z</div>
      </div>
      <div class="card" data-name="hazel_l">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-8F76EA2E6D86E01A0BD0A30042FF7CA2-Png/150/150/AvatarHeadshot/Png/noFilter" alt="Hazel_L" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">Hazel_L</div>
      </div>
      <div class="card" data-name="ellie_q">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-D1C987E4501DE515E2363B0971F1C273-Png/150/150/AvatarHeadshot/Png/noFilter" alt="Ellie_q" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">Ellie_q</div>
      </div>
      <div class="card" data-name="aaliyah_n">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-E1F60A2B443E8B3CD55D55DBB590B033-Png/150/150/AvatarHeadshot/Png/noFilter" alt="Aaliyah_N" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">Aaliyah_N</div>
      </div>
      <div class="card" data-name="willow_s">
        <img src="https://tr.rbxcdn.com/30DAY-AvatarHeadshot-CE347962EC85E4C3C9C1AB75CD269F41-Png/150/150/AvatarHeadshot/Png/noFilter" alt="willow_s" loading="lazy" onerror="this.src='https://via.placeholder.com/150/161922/00ff66?text=No+Img'">
        <div class="username">willow_s</div>
      </div>
    </div>

    <div class="empty-state" id="emptyState">No matching username found.</div>
  </div>

  <script>
    const searchInput = document.getElementById("searchInput");
    const cards = Array.from(document.querySelectorAll(".card"));
    const visibleCount = document.getElementById("visible-count");
    const emptyState = document.getElementById("emptyState");

    searchInput.addEventListener("input", () => {
      const query = searchInput.value.trim().toLowerCase();
      let shown = 0;

      cards.forEach((card) => {
        const name = card.dataset.name || "";
        const match = name.includes(query);
        card.style.display = match ? "" : "none";
        if (match) shown++;
      });

      visibleCount.textContent = shown;
      emptyState.style.display = shown === 0 ? "block" : "none";
    });
  </script>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
