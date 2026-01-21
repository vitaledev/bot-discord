import javax.swing.*;
import javax.swing.border.EmptyBorder;
import java.awt.*;
import java.io.File;
import java.io.PrintWriter;
import java.net.Socket;

public class Soundpad extends JFrame {

    public Soundpad() {
        super("Controle do Bot Discord");
        setSize(760, 540);
        setDefaultCloseOperation(EXIT_ON_CLOSE);
        setLayout(new BorderLayout());
        setLocationRelativeTo(null);

        JPanel header = new JPanel(new BorderLayout(12, 12));
        header.setBorder(new EmptyBorder(12, 12, 8, 12));
        header.setBackground(new Color(32, 34, 37));
        JLabel title = new JLabel("Soundpad do Bot Discord");
        title.setFont(new Font("Segoe UI", Font.BOLD, 20));
        title.setForeground(Color.WHITE);
        JLabel subtitle = new JLabel("Audios locais em /audios");
        subtitle.setFont(new Font("Segoe UI", Font.PLAIN, 12));
        subtitle.setForeground(new Color(200, 200, 200));
        JPanel titleBox = new JPanel(new GridLayout(0, 1));
        titleBox.setOpaque(false);
        titleBox.add(title);
        titleBox.add(subtitle);
        header.add(titleBox, BorderLayout.WEST);

        JPanel topControls = new JPanel(new FlowLayout(FlowLayout.RIGHT, 8, 0));
        topControls.setOpaque(false);
        JButton btnConectar = new JButton("Conectar na Voz");
        JButton btnParar = new JButton("Parar Audio");
        JButton btnSair = new JButton("Sair da Voz");
        btnConectar.setBackground(new Color(144, 238, 144));
        btnParar.setBackground(new Color(255, 228, 181));
        btnSair.setBackground(new Color(255, 182, 193));
        topControls.add(btnConectar);
        topControls.add(btnParar);
        topControls.add(btnSair);
        header.add(topControls, BorderLayout.EAST);

        JTabbedPane tabs = new JTabbedPane(JTabbedPane.LEFT);
        tabs.setBorder(new EmptyBorder(8, 12, 12, 12));
        tabs.setFont(new Font("Segoe UI", Font.BOLD, 12));
        tabs.add("Reacoes", criarCategoria(new String[][]{
                {"Alerta", "alert.mp3"},
                {"Confuso", "confuse.mp3"},
                {"Wow", "wow.mp3"}
        }));

        tabs.add("Risadas", criarCategoria(new String[][]{
                {"Riso", "laugh.mp3"},
                {"Oiiaii", "oiiaii.mp3"}
        }));

        tabs.add("Memes", criarCategoria(new String[][]{
                {"Buzina", "horn.mp3"},
                {"Imbroxavel", "imbroxavel.mp3"}
        }));

        tabs.add("Politica", criarCategoria(new String[][]{
                {"Goza em mim", "goza em mim bolsonaro.mp3"}
        }));

        tabs.add("Musica", criarCategoria(new String[][]{
                {"Tambor", "drum.mp3"},
                {"Sino", "bell.mp3"}
        }));

        add(header, BorderLayout.NORTH);
        add(tabs, BorderLayout.CENTER);

        // Acoes
        btnConectar.addActionListener(e -> enviar("conectar"));
        btnParar.addActionListener(e -> enviar("stop"));
        btnSair.addActionListener(e -> enviar("desconectar"));
    }

    private JButton criarBotaoSom(String label, String arquivo) {
        JButton btn = new JButton(label);
        btn.setBackground(new Color(173, 216, 230));
        btn.setFont(new Font("Segoe UI", Font.PLAIN, 13));
        btn.addActionListener(e -> {
            String caminho = "audios" + File.separator + arquivo;
            if (!new File(caminho).exists()) {
                JOptionPane.showMessageDialog(this, "Arquivo nao encontrado: " + caminho);
                return;
            }
            enviar("play:" + caminho);
        });
        return btn;
    }

    private JPanel criarCategoria(String[][] sons) {
        JPanel panel = new JPanel(new GridLayout(0, 1, 8, 8));
        panel.setBorder(new EmptyBorder(12, 12, 12, 12));
        panel.setBackground(new Color(250, 250, 250));

        for (String[] s : sons) {
            JButton btn = criarBotaoSom(s[0], s[1]);
            panel.add(btn);
        }
        return panel;
    }

    private void enviar(String msg) {
        new Thread(() -> {
            try (Socket s = new Socket("127.0.0.1", 5000)) {
                System.out.println("Enviando comando: " + msg);
                PrintWriter out = new PrintWriter(s.getOutputStream(), true);
                out.println(msg);
                System.out.println("Comando enviado.");
            } catch (Exception e) {
                System.out.println("Falha ao enviar: " + e.getMessage());
                JOptionPane.showMessageDialog(this, "Erro: O Python esta rodando?\n" + e.getMessage());
            }
        }).start();
    }

    public static void main(String[] args) {
        SwingUtilities.invokeLater(() -> new Soundpad().setVisible(true));
    }
}
